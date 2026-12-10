# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
"""Additional independently implemented continuous optimizers for MORP.

Implementations follow the update equations described in the cited original
papers. They are research baselines, not claims of universal superiority.
"""
from __future__ import annotations

from math import gamma, pi, sin, cos, exp
from time import perf_counter
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult
from metaheuristic_lab.core.diversity import normalized_population_diversity


def _finish(name: str, problem: ContinuousProblem, seed: int, start: float,
            evaluator: ObjectiveEvaluator, best_x: np.ndarray, best_f: float,
            trace: list[dict[str, Any]], metadata: dict[str, Any]) -> OptimizationResult:
    return OptimizationResult(best_x, best_f, evaluator.nfe, perf_counter()-start,
                              trace, seed, name, problem.name, metadata=metadata)


class _Population(OptimizationAlgorithm):
    minimum_population_size = 4
    name = "Population"
    family = "swarm"

    def _init(self, problem: ContinuousProblem, seed: int, max_evals: int):
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(int(self.population_size), max_evals)
        x = rng.uniform(lo, hi, (n, problem.dimension))
        f = np.array([evaluator.evaluate(row) for row in x])
        best = int(np.argmin(f))
        trace = [{"nfe": evaluator.nfe, "best_so_far": float(f[best]),
                  "population_diversity": normalized_population_diversity(x, lo, hi)}]
        return rng, evaluator, lo, hi, x, f, x[best].copy(), float(f[best]), trace

    def _record(self, evaluator, x, lo, hi, best_x, best_f, trace, callback, max_evals):
        point = {"nfe": evaluator.nfe, "best_so_far": float(best_f),
                 "population_diversity": normalized_population_diversity(x, lo, hi)}
        trace.append(point)
        if callback:
            callback({**point, "max_evals": max_evals})


class FireflyAlgorithm(_Population):
    name = "FA"
    family = "swarm"
    description = "Attraction-based swarm search with distance-decaying attractiveness and randomization."
    def __init__(self, population_size: int = 25, alpha: float = 0.25, beta0: float = 1.0, gamma_: float = 1.0):
        if population_size < 2 or alpha < 0 or beta0 < 0 or gamma_ < 0: raise ValueError("Invalid FA parameters")
        self.population_size, self.alpha, self.beta0, self.gamma = population_size, alpha, beta0, gamma_
    def optimize(self, problem, *, seed, max_evals, progress_callback=None):
        rng, ev, lo, hi, x, f, bx, bf, trace = self._init(problem, seed, max_evals); start=perf_counter(); span=hi-lo
        while ev.remaining:
            order=np.argsort(f)
            for i in order[::-1]:
                if not ev.remaining: break
                for j in order:
                    if not ev.remaining: break
                    if f[j] < f[i]:
                        r2=float(np.sum(((x[i]-x[j])/span)**2)); beta=self.beta0*np.exp(-self.gamma*r2)
                        candidate=np.clip(x[i]+beta*(x[j]-x[i])+self.alpha*(rng.random(problem.dimension)-.5)*span,lo,hi)
                        value=ev.evaluate(candidate)
                        if value < f[i]: x[i],f[i]=candidate,value
                        if value < bf: bx,bf=candidate.copy(),float(value)
                if ev.nfe % max(1,max_evals//100)==0 or not ev.remaining: self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"alpha":self.alpha,"beta0":self.beta0,"gamma":self.gamma})


class BatAlgorithm(_Population):
    name="BA"; family="swarm"
    description="Frequency-controlled bat search with velocity, loudness and pulse-rate adaptation."
    def __init__(self,population_size=25,frequency_min=0.0,frequency_max=2.0,loudness=0.9,pulse_rate=0.5):
        if population_size<2 or frequency_min<0 or frequency_max<=frequency_min or not 0<loudness<=1 or not 0<=pulse_rate<=1: raise ValueError("Invalid BA parameters")
        self.population_size,self.fmin,self.fmax,self.loudness,self.pulse_rate=population_size,frequency_min,frequency_max,loudness,pulse_rate
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter(); v=np.zeros_like(x); A=np.full(len(x),self.loudness); r=np.full(len(x),self.pulse_rate); span=hi-lo
        while ev.remaining:
            for i in range(len(x)):
                if not ev.remaining: break
                freq=rng.uniform(self.fmin,self.fmax); v[i]+= (x[i]-bx)*freq; cand=bx+v[i]
                if rng.random()>r[i]: cand=bx+rng.normal(0,.01,problem.dimension)*span
                cand=np.clip(cand,lo,hi); value=ev.evaluate(cand)
                if value<=f[i] and rng.random()<A[i]: x[i],f[i]=cand,value; A[i]*=.97; r[i]=self.pulse_rate*(1-np.exp(-.01*ev.nfe))
                if value<bf: bx,bf=cand.copy(),float(value)
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"frequency_range":[self.fmin,self.fmax],"initial_loudness":self.loudness,"initial_pulse_rate":self.pulse_rate})


class SineCosineAlgorithm(_Population):
    name="SCA"; family="mathematics-based"
    description="Population search using sine/cosine position updates around the incumbent."
    def __init__(self,population_size=30,a=2.0):
        if population_size<2 or a<=0: raise ValueError("Invalid SCA parameters")
        self.population_size,self.a=population_size,a
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter()
        while ev.remaining:
            progress=ev.nfe/max_evals; r1=self.a*(1-progress)
            for i in range(len(x)):
                if not ev.remaining: break
                r2=rng.uniform(0,2*pi,problem.dimension); r3=rng.uniform(0,2,problem.dimension); r4=rng.random(problem.dimension)
                delta=np.abs(r3*bx-x[i]); step=np.where(r4<.5,np.sin(r2),np.cos(r2))*r1*delta
                cand=np.clip(x[i]+step,lo,hi); value=ev.evaluate(cand); x[i],f[i]=cand,value
                if value<bf: bx,bf=cand.copy(),float(value)
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"a":self.a,"schedule":"linear"})


class HarmonySearch(_Population):
    name="HS"; family="music-inspired"
    description="Memory-based search using harmony memory consideration, pitch adjustment and random selection."
    def __init__(self,population_size=30,harmony_memory_rate=.95,pitch_adjustment_rate=.3,bandwidth=.01):
        if population_size<2 or not 0<=harmony_memory_rate<=1 or not 0<=pitch_adjustment_rate<=1 or bandwidth<0: raise ValueError("Invalid HS parameters")
        self.population_size,self.hmr,self.par,self.bw=population_size,harmony_memory_rate,pitch_adjustment_rate,bandwidth
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter(); span=hi-lo
        while ev.remaining:
            cand=np.empty(problem.dimension)
            for d in range(problem.dimension):
                if rng.random()<self.hmr:
                    cand[d]=x[rng.integers(len(x)),d]
                    if rng.random()<self.par: cand[d]+=rng.uniform(-1,1)*self.bw*span[d]
                else: cand[d]=rng.uniform(lo[d],hi[d])
            cand=np.clip(cand,lo,hi); value=ev.evaluate(cand); worst=int(np.argmax(f))
            if value<f[worst]: x[worst],f[worst]=cand,value
            if value<bf: bx,bf=cand.copy(),float(value)
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"harmony_memory_rate":self.hmr,"pitch_adjustment_rate":self.par,"bandwidth":self.bw})


class CuckooSearch(_Population):
    name="CS"; family="swarm"
    description="Lévy-flight nest proposals with elitist replacement and probabilistic nest abandonment."
    def __init__(self,population_size=25,abandonment_probability=.25,levy_beta=1.5):
        if population_size<2 or not 0<=abandonment_probability<=1 or not 1<levy_beta<2: raise ValueError("Invalid CS parameters")
        self.population_size,self.pa,self.beta=population_size,abandonment_probability,levy_beta
    def _levy(self,rng,shape):
        sigma=(gamma(1+self.beta)*sin(pi*self.beta/2)/(gamma((1+self.beta)/2)*self.beta*2**((self.beta-1)/2)))**(1/self.beta)
        return rng.normal(0,sigma,shape)/np.maximum(np.abs(rng.normal(0,1,shape)),1e-12)**(1/self.beta)
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter(); span=hi-lo
        while ev.remaining:
            i=int(rng.integers(len(x))); cand=np.clip(x[i]+.01*self._levy(rng,problem.dimension)*span,lo,hi); value=ev.evaluate(cand)
            j=int(rng.integers(len(x)))
            if value<f[j]: x[j],f[j]=cand,value
            if value<bf: bx,bf=cand.copy(),float(value)
            abandon=rng.random(len(x))<self.pa
            if np.any(abandon):
                x[abandon]=rng.uniform(lo,hi,(int(abandon.sum()),problem.dimension))
                for k in np.flatnonzero(abandon):
                    if not ev.remaining: break
                    f[k]=ev.evaluate(x[k]);
                    if f[k]<bf: bx,bf=x[k].copy(),float(f[k])
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"abandonment_probability":self.pa,"levy_beta":self.beta})


class MothFlameOptimizer(_Population):
    name="MFO"; family="swarm"
    description="Spiral moth trajectories around ranked flame positions with a decreasing flame count."
    def __init__(self,population_size=30,spiral_constant=1.0):
        if population_size<2 or spiral_constant<=0: raise ValueError("Invalid MFO parameters")
        self.population_size,self.b=population_size,spiral_constant
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter(); flames=x[np.argsort(f)].copy(); ff=np.sort(f).copy()
        while ev.remaining:
            progress=ev.nfe/max_evals; count=max(1,int(round(len(x)-(len(x)-1)*progress)))
            for i in range(len(x)):
                if not ev.remaining: break
                j=min(i,count-1); distance=np.abs(flames[j]-x[i]); t=float(rng.uniform(-1,1))
                cand=np.clip(distance*np.exp(self.b*t)*np.cos(2*pi*t)+flames[j],lo,hi); value=ev.evaluate(cand)
                if value<f[i]: x[i],f[i]=cand,value
                if value<bf: bx,bf=cand.copy(),float(value)
            merged=np.vstack([flames,x]); vals=np.r_[ff,f]; idx=np.argsort(vals)[:len(x)]; flames,ff=merged[idx].copy(),vals[idx].copy()
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"spiral_constant":self.b})


class SalpSwarmAlgorithm(_Population):
    name="SSA"; family="swarm"
    description="Leader-follower chain search with a time-decreasing exploration coefficient."
    def __init__(self,population_size=30):
        if population_size<2: raise ValueError("SSA requires population_size >= 2")
        self.population_size=population_size
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter()
        while ev.remaining:
            c1=2*np.exp(-((4*ev.nfe/max_evals)**2))
            for i in range(len(x)):
                if not ev.remaining: break
                if i==0:
                    c2=rng.random(problem.dimension); c3=rng.random(problem.dimension); step=c1*((hi-lo)*c2+lo)
                    cand=np.where(c3<.5,bx+step,bx-step)
                else: cand=.5*(x[i]+x[i-1])
                cand=np.clip(cand,lo,hi); value=ev.evaluate(cand); x[i],f[i]=cand,value
                if value<bf: bx,bf=cand.copy(),float(value)
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"leader_schedule":"exponential"})


class AntLionOptimizer(_Population):
    name="ALO"; family="swarm"
    description="Ant random walks guided by selected antlions and the current elite."
    def __init__(self,population_size=30):
        if population_size<2: raise ValueError("ALO requires population_size >= 2")
        self.population_size=population_size
    def optimize(self,problem,*,seed,max_evals,progress_callback=None):
        rng,ev,lo,hi,x,f,bx,bf,trace=self._init(problem,seed,max_evals); start=perf_counter(); lions=x.copy(); lf=f.copy(); span=hi-lo
        while ev.remaining:
            rank=np.maximum(1, len(lf)-np.argsort(np.argsort(lf)))
            probs=rank/rank.sum()
            for i in range(len(x)):
                if not ev.remaining: break
                antlion=lions[rng.choice(len(lions),p=probs)]; elite=bx
                shrink=1+10*(ev.nfe/max_evals)
                # Generate two cumulative +/-1 random walks, then normalize each
                # coordinate into shrinking antlion- and elite-centred intervals.
                steps=max(8, 2*problem.dimension)
                walk_a=np.cumsum(rng.choice((-1.0,1.0),size=(steps,problem.dimension)),axis=0)
                walk_e=np.cumsum(rng.choice((-1.0,1.0),size=(steps,problem.dimension)),axis=0)
                def normalize_walk(walk, center):
                    wmin=walk.min(axis=0); wmax=walk.max(axis=0)
                    safe=np.where(wmax>wmin,wmax-wmin,1.0)
                    radius=span/(2*shrink)
                    return center-radius+((walk-wmin)/safe)*(2*radius)
                walk1=normalize_walk(walk_a,antlion); walk2=normalize_walk(walk_e,elite)
                cand=np.clip(.5*(walk1[-1]+walk2[-1]),lo,hi); value=ev.evaluate(cand)
                if value<lf.max():
                    worst=int(np.argmax(lf)); lions[worst],lf[worst]=cand,value
                x[i]=cand; f[i]=value
                if value<bf: bx,bf=cand.copy(),float(value)
            self._record(ev,x,lo,hi,bx,bf,trace,progress_callback,max_evals)
        return _finish(self.name,problem,seed,start,ev,bx,bf,trace,{"population_size":len(x),"elite_guidance":True})
