# SPDX-FileCopyrightText: 2026 MORP contributors
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
"""Final PySOA comparator candidates: TS, COVIDOA and xSCMA-ES.

Implementations are independent Python translations/derivations. Their status
and unresolved source/parameter ambiguities are exposed in OptimizationResult.metadata.
"""
from __future__ import annotations

from math import sqrt, pi
from time import perf_counter
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


def _clip(x: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    return np.clip(np.asarray(x, dtype=float), lo, hi)


def _trace(nfe: int, best: float, pop: np.ndarray, lo: np.ndarray, hi: np.ndarray):
    return {"nfe": int(nfe), "best_so_far": float(best),
            "population_diversity": float(normalized_population_diversity(pop, lo, hi))}


def _finish(name, problem, seed, evaluator, bx, bf, start, trace, metadata):
    return OptimizationResult(bx, bf, evaluator.nfe, perf_counter() - start,
                              trace, seed, name, problem.name, metadata=metadata)


class TransitSearch(OptimizationAlgorithm):
    """Transit Search (TS), five astronomical search phases."""
    name = "TS"
    family = "physics"
    description = "Transit Search with galaxy, transit, planet, neighbor and exploitation phases."
    minimum_population_size = 3

    def __init__(self, population_size: int = 30, main_stars: int = 3,
                 signal_to_noise: int = 10, gravitational_constant: float = 0.1):
        if population_size < 3 or main_stars < 1 or signal_to_noise < 1:
            raise ValueError("TS requires positive ns/SN and population_size >= 3")
        if gravitational_constant <= 0:
            raise ValueError("gravitational_constant must be positive")
        self.population_size = int(population_size)
        self.main_stars = int(main_stars)
        self.signal_to_noise = int(signal_to_noise)
        self.gravitational_constant = float(gravitational_constant)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds(); width = hi - lo; dim = problem.dimension
        n = self.population_size
        if max_evals < min(n, self.main_stars):
            raise ValueError("max_evals is too small for TS initialization")
        start = perf_counter(); trace = []; interval = max(1, max_evals // 100)
        # Galaxy phase: choose a center and sample ns*SN habitable regions.
        galaxy = rng.uniform(lo, hi)
        region_count = max(self.main_stars, min(n, self.main_stars * self.signal_to_noise))
        regions = []
        for _ in range(region_count):
            direction = rng.choice((-1.0, 1.0))
            c1, c2 = rng.random(dim), rng.random(dim)
            lr = rng.uniform(lo, hi)
            candidate = galaxy + direction * c1 * galaxy + lr - (c2 ** 3) * lr
            regions.append(_clip(candidate, lo, hi))
        regions = np.asarray(regions)
        vals = np.full(len(regions), np.inf)
        for i, x in enumerate(regions):
            if not evaluator.remaining: break
            vals[i] = evaluator.evaluate(x)
        order = np.argsort(vals)
        stars = regions[order[:min(self.main_stars, len(order))]].copy()
        star_fit = vals[order[:len(stars)]].copy()
        best_i = int(np.argmin(star_fit)); bx = stars[best_i].copy(); bf = float(star_fit[best_i])
        iteration = 1
        while evaluator.remaining:
            new_stars = stars.copy(); new_fit = star_fit.copy()
            for i in range(len(stars)):
                if not evaluator.remaining: break
                # Transit phase: compare old and perturbed luminosity at a random telescope.
                telescope = rng.uniform(lo, hi)
                rank = 1 + int(np.sum(star_fit < star_fit[i]))
                d_old = float(np.linalg.norm(stars[i] - telescope)) + 1e-12
                light_old = (rank / max(1, len(stars))) / (d_old * d_old)
                c6, c7 = rng.random(dim), rng.random(dim)
                star_new = _clip(stars[i] + c6 * stars[i] - (c7 ** 3) * stars[i], lo, hi)
                d_new = float(np.linalg.norm(star_new - telescope)) + 1e-12
                light_new = (rank / max(1, len(stars))) / (d_new * d_new)
                transit = light_new < light_old
                if transit:
                    # Planet phase: estimate a candidate from SN possible orbital zones.
                    rl = np.divide(star_new, stars[i], out=np.ones(dim), where=np.abs(stars[i]) > 1e-12)
                    lz = (rng.random(dim) * telescope + rl * stars[i]) / 2.0
                    planets = []
                    for _ in range(self.signal_to_noise):
                        z = int(rng.integers(1, 4)); c9 = rng.random(dim); c10 = rng.uniform(-1, 1, dim)
                        if z == 1: candidate = lz + c9 * width
                        elif z == 2: candidate = lz - c9 * width
                        else: candidate = lz + c10 * width
                        planets.append(_clip(candidate, lo, hi))
                else:
                    # Neighbor phase: search around the newly observed star.
                    lz = (rng.random(dim) * star_new + rng.uniform(lo, hi)) / 2.0
                    planets = []
                    for _ in range(self.signal_to_noise):
                        z = int(rng.integers(1, 4)); c9 = rng.random(dim); c10 = rng.uniform(-1, 1, dim)
                        if z == 1: candidate = lz + c9 * width
                        elif z == 2: candidate = lz - c9 * width
                        else: candidate = lz + c10 * width
                        planets.append(_clip(candidate, lo, hi))
                for candidate in planets:
                    if not evaluator.remaining: break
                    value = evaluator.evaluate(candidate)
                    if value < new_fit[i]:
                        new_fit[i], new_stars[i] = value, candidate.copy()
                    if value < bf: bf, bx = float(value), candidate.copy()
            stars, star_fit = new_stars, new_fit
            # Exploitation/development phase: shrink random perturbations around elite star.
            if evaluator.remaining:
                radius = width * max(0.002, 0.05 * (1.0 - iteration / max(2, max_evals / max(1, n))))
                candidate = _clip(bx + self.gravitational_constant * rng.normal(size=dim) * radius, lo, hi)
                value = evaluator.evaluate(candidate)
                if value < bf: bx, bf = candidate.copy(), float(value)
            if evaluator.nfe % interval == 0 or not evaluator.remaining:
                point = _trace(evaluator.nfe, bf, stars, lo, hi); trace.append(point)
                if progress_callback: progress_callback({**point, "max_evals": max_evals})
            iteration += 1
        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, bf, stars, lo, hi))
        return _finish(self.name, problem, seed, evaluator, bx, bf, start, trace, {
            "population_size": n, "main_stars_ns": self.main_stars,
            "signal_to_noise_SN": self.signal_to_noise,
            "gravitational_constant_G": self.gravitational_constant,
            "variant": "author-paper TS five-phase independent Python implementation",
            "source_python": "https://github.com/M-Mirrashid/Transit-Search-Optimization-Algorithm",
            "source_matlab": "https://www.mathworks.com/matlabcentral/fileexchange/112600-transit-search-optimization-algorithm-2022-matlab-codes",
            "paper": "Mirrashid & Naderpour (2022), Results in Control and Optimization 7, 100127, DOI 10.1016/j.rico.2022.100127",
            "validation_status": "paper-derived; author Python archive is available but not byte-inspected in this run; MATLAB parity pending",
            "parameter_note": "ns=3, SN=10, G=0.1 follow PySOA Table 4. The article does not specify all random-zone constants in Table 4; implementation records a paper-derived interpretation.",
        })


class CoronavirusDiseaseOptimizationAlgorithm(OptimizationAlgorithm):
    """COVIDOA: frameshift-generated proteins, crossover and mutation."""
    name = "COVIDOA"
    family = "evolutionary"
    description = "Coronavirus replication lifecycle optimizer with +1 frameshifting, protein crossover and mutation."
    minimum_population_size = 2

    def __init__(self, population_size: int = 30, mutation_rate: float = 0.1,
                 number_of_proteins: int = 2, shifting_number: int = 1):
        if population_size < 2 or not 0 <= mutation_rate <= 1:
            raise ValueError("invalid COVIDOA population or mutation rate")
        if number_of_proteins < 2 or shifting_number < 1:
            raise ValueError("COVIDOA requires at least two proteins and positive shift")
        self.population_size = int(population_size); self.mutation_rate = float(mutation_rate)
        self.number_of_proteins = int(number_of_proteins); self.shifting_number = int(shifting_number)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        rng = np.random.default_rng(seed); evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds(); n = min(self.population_size, max_evals); dim = problem.dimension
        pop = rng.uniform(lo, hi, size=(n, dim)); fit = np.full(n, np.inf)
        bx = pop[0].copy(); bf = float("inf"); start = perf_counter(); trace=[]
        interval=max(1,max_evals//100)
        for i in range(n):
            if not evaluator.remaining: break
            fit[i]=evaluator.evaluate(pop[i])
            if fit[i]<bf: bf,bx=float(fit[i]),pop[i].copy()
        iteration=1
        while evaluator.remaining:
            for i in range(n):
                if not evaluator.remaining: break
                parent=pop[i].copy()
                proteins=[]
                # +s frame shift: shift parent right, fill vacated coordinates uniformly.
                for _ in range(self.number_of_proteins):
                    shift=min(self.shifting_number,dim)
                    protein=np.empty(dim,dtype=float)
                    protein[:shift]=rng.uniform(lo[:shift],hi[:shift])
                    protein[shift:]=parent[:-shift] if shift<dim else np.array([],dtype=float)
                    proteins.append(protein)
                # Recombine the two or more proteins coordinate-wise (uniform crossover).
                child=proteins[0].copy()
                for protein in proteins[1:]:
                    mask=rng.random(dim)<0.5
                    child[mask]=protein[mask]
                # Mutation: replace selected genes by fresh values in the box.
                mutation_mask=rng.random(dim)<self.mutation_rate
                if np.any(mutation_mask):
                    child[mutation_mask]=rng.uniform(lo[mutation_mask],hi[mutation_mask])
                child=_clip(child,lo,hi)
                value=evaluator.evaluate(child)
                if value<fit[i]: pop[i],fit[i]=child,value
                if value<bf: bx,bf=child.copy(),float(value)
            if evaluator.nfe % interval == 0 or not evaluator.remaining:
                point=_trace(evaluator.nfe,bf,pop,lo,hi); trace.append(point)
                if progress_callback: progress_callback({**point,"max_evals":max_evals})
            iteration+=1
        if not trace or trace[-1]["nfe"]!=evaluator.nfe: trace.append(_trace(evaluator.nfe,bf,pop,lo,hi))
        return _finish(self.name,problem,seed,evaluator,bx,bf,start,trace,{
            "population_size":n,"mutation_rate_MR":self.mutation_rate,
            "number_of_proteins_Np":self.number_of_proteins,
            "shifting_number_Shn":self.shifting_number,
            "variant":"single-objective COVIDOA paper-derived implementation",
            "source_matlab":"https://www.mathworks.com/matlabcentral/fileexchange/118775-coronavirus-disease-optimization-algorithm-covidoa",
            "paper":"Khalid, Hosny & Mirjalili (2022), Neural Computing and Applications 34, 22465–22492, DOI 10.1007/s00521-022-07639-x",
            "validation_status":"paper-derived; author MATLAB archive not directly ported; MATLAB parity pending",
            "parameter_note":"MR=0.1, Np=2, Shn=1 follow PySOA Table 4. Uniform coordinate-wise crossover is an explicit interpretation of the original paper's protein crossover stage and must be checked against COVIDOA.m.",
        })


class ExponentialSimplifiedCMAES(OptimizationAlgorithm):
    """xSCMA-ES candidate using first-order multiplicative mutation-matrix adaptation.

    The accessible publisher abstract confirms the M-matrix first-order exponential
    update and Heaviside gating. Exact equations are not fully exposed in the public
    text available here, so this is deliberately labelled paper-derived candidate,
    not author-code-equivalent.
    """
    name = "xSCMA-ES"
    family = "evolutionary"
    description = "Exponential Simplified CMA-ES with direct multiplicative mutation-matrix adaptation."
    minimum_population_size = 4

    def __init__(self, population_size: int = 30, parents: int | None = None,
                 initial_sigma_fraction: float = 0.3):
        if population_size < 4: raise ValueError("xSCMA-ES requires population_size >= 4")
        self.population_size=int(population_size)
        self.parents=int(parents if parents is not None else population_size//2)
        if not 1 <= self.parents < self.population_size: raise ValueError("parents must be in [1, population_size)")
        if initial_sigma_fraction<=0: raise ValueError("initial_sigma_fraction must be positive")
        self.initial_sigma_fraction=float(initial_sigma_fraction)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        rng=np.random.default_rng(seed); evaluator=ObjectiveEvaluator(problem,max_evals)
        lo,hi=problem.bounds(); width=hi-lo; d=problem.dimension; lam=self.population_size; mu=self.parents
        if max_evals<lam: raise ValueError("max_evals must cover the initial xSCMA-ES population")
        weights=np.log(mu+0.5)-np.log(np.arange(1,mu+1)); weights/=np.sum(weights)
        mueff=1.0/np.sum(weights**2)
        cc=(4+mueff/d)/(d+4+2*mueff/d); cs=(mueff+2)/(d+mueff+5)
        c1=2/((d+1.3)**2+mueff); cmu=min(1-c1,2*(mueff-2+1/mueff)/((d+2)**2+mueff))
        damps=1+2*max(0,sqrt((mueff-1)/(d+1))-1)+cs
        chi=sqrt(d)*(1-1/(4*d)+1/(21*d*d))
        mean=(lo+hi)/2; sigma=self.initial_sigma_fraction*float(np.mean(width)); M=np.eye(d)
        pc=np.zeros(d); ps=np.zeros(d); bestx=mean.copy(); bestf=float("inf")
        start=perf_counter(); trace=[]; interval=max(1,max_evals//100); generation=0
        while evaluator.remaining>=lam:
            z=rng.normal(size=(lam,d)); y=z@M.T; candidates=_clip(mean+sigma*y,lo,hi)
            vals=np.array([evaluator.evaluate(candidates[i]) for i in range(lam)])
            order=np.argsort(vals); oldmean=mean.copy(); selected=candidates[order[:mu]]
            ysel=(selected-oldmean)/max(sigma,1e-15); mean=np.sum(weights[:,None]*selected,axis=0)
            y_w=(mean-oldmean)/max(sigma,1e-15)
            # Heaviside gate controls the evolution path when the normalized path length is acceptable.
            ps=(1-cs)*ps+sqrt(cs*(2-cs)*mueff)*(y_w @ np.linalg.pinv(M).T)
            hsig=float(np.linalg.norm(ps)/sqrt(1-(1-cs)**(2*(generation+1))) < (1.4+2/(d+1))*chi)
            pc=(1-cc)*pc+hsig*sqrt(cc*(2-cc)*mueff)*y_w
            rank_mu=np.zeros((d,d))
            for w, yi in zip(weights, ysel): rank_mu += w*np.outer(yi,yi)
            # First-order exponential/multiplicative M adaptation. This is a
            # transparent reconstruction; exact article Eq. constants must be verified.
            A=(c1*(np.outer(pc,pc)-np.eye(d))+cmu*(rank_mu-np.eye(d)))*0.5
            M=M@(np.eye(d)+A)
            # Keep M numerically bounded without eigendecomposition.
            M=np.nan_to_num(M,nan=0.0,posinf=1e6,neginf=-1e6)
            sigma*=float(np.exp((cs/damps)*(np.linalg.norm(ps)/chi-1)))
            sigma=float(np.clip(sigma,1e-12,float(np.max(width))))
            # Greedy best-so-far is independent of the recombination mean.
            if vals[order[0]]<bestf: bestf=float(vals[order[0]]); bestx=candidates[order[0]].copy()
            generation+=1
            point=_trace(evaluator.nfe,bestf,candidates,lo,hi); trace.append(point)
            if progress_callback: progress_callback({**point,"max_evals":max_evals})
        # Exact-NFE tail: evaluate remaining candidates without an incomplete distribution update.
        if evaluator.remaining:
            candidates=_clip(mean+sigma*rng.normal(size=(evaluator.remaining,d))@M.T,lo,hi)
            for candidate in candidates:
                value=evaluator.evaluate(candidate)
                if value<bestf: bestf=float(value); bestx=candidate.copy()
        if not trace or trace[-1]["nfe"]!=evaluator.nfe: trace.append(_trace(evaluator.nfe,bestf,np.asarray([bestx]),lo,hi))
        return _finish(self.name,problem,seed,evaluator,bestx,bestf,start,trace,{
            "population_size":lam,"parents_mu":mu,"initial_sigma_fraction":self.initial_sigma_fraction,
            "variant":"xSCMA-ES paper-derived first-order M-matrix candidate",
            "paper":"Karmakar et al. (2023), Swarm and Evolutionary Computation 79, 101296, DOI 10.1016/j.swevo.2023.101296",
            "source":"https://www.sciencedirect.com/science/article/pii/S221065022300069X",
            "validation_status":"provisional equation reconstruction; exact publisher equations and author implementation must be checked before scientific certification",
            "critical_note":"Publisher abstract confirms direct M-matrix multiplicative first-order exponential update and Heaviside gating, but the exact full-text update constants were not accessible in this session. This candidate must not be reported as a verified xSCMA-ES reproduction yet.",
            "parameter_note":"PySOA Table 4 gives μ as population-dependent and σ as bound-dependent but does not state explicit formulas. This implementation uses μ=floor(N/2) and σ0=0.3*mean(ub-lb), both declared in metadata as assumptions.",
        })
