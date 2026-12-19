# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
"""The 23 classical benchmark problems listed in PySOA (2026), Appendix A.

This is a dedicated paper-suite adapter; it intentionally does not alter MORP's
existing general-purpose classical catalogue. Fixed-dimension functions retain
the dimensions stated in the paper. F7 is stochastic in the paper and therefore
requires an explicit noise policy/seed.
"""
from __future__ import annotations

from typing import Callable
import numpy as np

from metaheuristic_lab.core.problem import ContinuousProblem


def _u(x: np.ndarray, a: float, k: float, m: int) -> float:
    return float(np.sum(np.where(x > a, k * (x - a) ** m,
                         np.where(x < -a, k * (-x - a) ** m, 0.0))))


def _sphere(x): return float(np.sum(x*x))
def _schwefel_222(x): return float(np.sum(np.abs(x)) + np.prod(np.abs(x)))
def _schwefel_12(x): return float(np.sum(np.cumsum(x) ** 2))
def _schwefel_221(x): return float(np.max(np.abs(x)))
def _rosenbrock(x): return float(np.sum(100.0*(x[1:]-x[:-1]**2)**2+(x[:-1]-1.0)**2))
def _step(x): return float(np.sum((x + 0.5)**2))
def _quartic_core(x): return float(np.dot(np.arange(1, x.size+1, dtype=float), x**4))
def _schwefel_226(x): return float(-np.sum(x*np.sin(np.sqrt(np.abs(x)))))
def _rastrigin(x): return float(10*x.size + np.sum(x*x-10*np.cos(2*np.pi*x)))
def _ackley(x):
    d=x.size
    return float(-20*np.exp(-0.2*np.sqrt(np.sum(x*x)/d))-np.exp(np.sum(np.cos(2*np.pi*x))/d)+20+np.e)
def _griewank(x): return float(1+np.sum(x*x)/4000-np.prod(np.cos(x/np.sqrt(np.arange(1,x.size+1)))))
def _penalty1(x):
    y=1+(x+1)/4
    core=10.0*np.sin(np.pi*y[0])**2 + np.sum((y[:-1]-1)**2*(1+10*np.sin(np.pi*y[1:])**2)) + (y[-1]-1)**2
    return float(np.pi/x.size*core + _u(x,10,100,4))
def _penalty2(x):
    core=np.sin(3*np.pi*x[0])**2 + np.sum((x[:-1]-1)**2*(1+np.sin(3*np.pi*x[1:]+1)**2)) + (x[-1]-1)**2*(1+np.sin(2*np.pi*x[-1])**2)
    return float(0.1*core + _u(x,5,100,4))

# Shekel's Foxholes constants (2D, 25 holes).
_AFOX = np.array([[ -32,-16,0,16,32]*5,
                  *([[-32]*5+[-16]*5+[0]*5+[16]*5+[32]*5]*1)], dtype=float)
# The conventional 5x5 grid is transposed into the standard a_ij arrangement.
_AFOX = np.array([[ -32,-32,-32,-32,-32,-16,-16,-16,-16,-16,0,0,0,0,0,16,16,16,16,16,32,32,32,32,32],
                  [ -32,-16,0,16,32,-32,-16,0,16,32,-32,-16,0,16,32,-32,-16,0,16,32,-32,-16,0,16,32]], dtype=float)

def _shekel_foxholes(x):
    d=np.sum((x[:,None]-_AFOX)**6, axis=0)
    j=np.arange(1,26,dtype=float)
    return float(1.0/(1.0/500.0+np.sum(1.0/(j+d))))

_KOW_A=np.array([0.1957,0.1947,0.1735,0.16,0.0844,0.0627,0.0456,0.0342,0.0323,0.0235,0.0246])
_KOW_B=1/np.array([0.25,0.5,1.0,2.0,4.0,6.0,8.0,10.0,12.0,14.0,16.0])
def _kowalik(x):
    b=_KOW_B
    return float(np.sum((_KOW_A-x[0]*(b*b+b*x[1])/(b*b+b*x[2]+x[3]))**2))
def _six_hump_camel(x):
    a,b=x
    return float((4-2.1*a*a+a**4/3)*a*a+a*b+(-4+4*b*b)*b*b)
def _branin(x):
    a,b=x; aa=1.0; bb=5.1/(4*np.pi**2); cc=5/np.pi; rr=6.0; ss=10.0; tt=1/(8*np.pi)
    return float(aa*(b-bb*a*a+cc*a-rr)**2+ss*(1-tt)*np.cos(a)+ss)
def _goldstein_price(x):
    a,b=x
    q=a+b+1
    p=19-14*a+3*a*a-14*b+6*a*b+3*b*b
    r=2*a-3*b
    s=18-32*a+12*a*a+48*b-36*a*b+27*b*b
    return float((1+q*q*p)*(30+r*r*s))

_H3_A=np.array([[3,10,30],[0.1,10,35],[3,10,30],[0.1,10,35]],float)
_H3_P=1e-4*np.array([[3689,1170,2673],[4699,4387,7470],[1091,8732,5547],[381,5743,8828]],float)
_H3_C=np.array([1.0,1.2,3.0,3.2])
def _hartmann3(x): return float(-np.sum(_H3_C*np.exp(-np.sum(_H3_A*(x[None,:]-_H3_P)**2,axis=1))))
_H6_A=np.array([[10,3,17,3.5,1.7,8],[0.05,10,17,0.1,8,14],[3,3.5,1.7,10,17,8],[17,8,0.05,10,0.1,14]],float)
_H6_P=1e-4*np.array([[1312,1696,5569,124,8283,5886],[2329,4135,8307,3736,1004,9991],[2348,1451,3522,2883,3047,6650],[4047,8828,8732,5743,1091,381]],float)
_H6_C=np.array([1.0,1.2,3.0,3.2])
def _hartmann6(x): return float(-np.sum(_H6_C*np.exp(-np.sum(_H6_A*(x[None,:]-_H6_P)**2,axis=1))))

_SHEKEL_A=np.array([[4,1,8,6,3,2,5,8,6,7],[4,1,8,6,7,9,5,1,2,3],[4,1,8,6,3,2,3,8,6,7],[4,1,8,6,7,9,3,1,2,3]],float)
_SHEKEL_C=np.array([0.1,0.2,0.2,0.4,0.4,0.6,0.3,0.7,0.5,0.5])
def _shekel(x,m): return float(-np.sum(1.0/(np.sum((x[:,None]-_SHEKEL_A[:,:m])**2,axis=0)+_SHEKEL_C[:m])))

# F7's original random[0,1) term is made explicit and seeded per problem instance.
def _quartic_noisy_factory(seed: int) -> Callable[[np.ndarray], float]:
    rng=np.random.default_rng(seed)
    def objective(x): return _quartic_core(x)+float(rng.random())
    return objective

_PAPER_SPECS = [
 (1,"Sphere",30,-100,100,0.0,_sphere,"deterministic"),
 (2,"Schwefel 2.22",30,-10,10,0.0,_schwefel_222,"deterministic"),
 (3,"Schwefel 1.2",30,-100,100,0.0,_schwefel_12,"deterministic"),
 (4,"Schwefel 2.21",30,-100,100,0.0,_schwefel_221,"deterministic"),
 (5,"Rosenbrock",30,-30,30,0.0,_rosenbrock,"deterministic"),
 (6,"Step",30,-100,0,0.0,_step,"deterministic"),
 (7,"Quartic with noise",30,-1.28,1.28,0.0,None,"stochastic"),
 (8,"Schwefel 2.26",30,-500,500,-5660.0,_schwefel_226,"deterministic"),
 (9,"Rastrigin",30,-5.12,5.12,0.0,_rastrigin,"deterministic"),
 (10,"Ackley",30,-32,32,0.0,_ackley,"deterministic"),
 (11,"Griewank",30,-600,600,0.0,_griewank,"deterministic"),
 (12,"Penalized 1",30,-50,50,7.42e-4,_penalty1,"deterministic"),
 (13,"Penalized 2",30,-100,100,1.0135,_penalty2,"deterministic"),
 (14,"Shekel's Foxholes",2,-65,65,0.998,_shekel_foxholes,"deterministic"),
 (15,"Kowalik",4,-5,5,0.001894,_kowalik,"deterministic"),
 (16,"Six-Hump Camel",2,-5,5,-1.0316,_six_hump_camel,"deterministic"),
 (17,"Branin",2,-5,5,0.39789,_branin,"deterministic"),
 (18,"Goldstein-Price",2,-2,2,3.0,_goldstein_price,"deterministic"),
 (19,"Hartmann 3D",3,1,3,-3.8628,_hartmann3,"deterministic"),
 (20,"Hartmann 6D",6,0,1,-3.322,_hartmann6,"deterministic"),
 (21,"Shekel 5",4,0,10,-10.1532,lambda x:_shekel(x,5),"deterministic"),
 (22,"Shekel 7",4,0,10,-10.4029,lambda x:_shekel(x,7),"deterministic"),
 (23,"Shekel 10",4,0,10,-10.5364,lambda x:_shekel(x,10),"deterministic"),
]


def pysoa_classical_benchmarks(*, noise_seed: int = 2026) -> dict[str, ContinuousProblem]:
    """Return the 23 functions from PySOA Appendix A, preserving fixed dimensions."""
    problems={}
    for fid,name,dim,lo,hi,opt,func,noise in _PAPER_SPECS:
        objective = _quartic_noisy_factory(noise_seed) if fid==7 else func
        meta={
            "suite":"PySOA Classical", "suite_id":"pysoa-classical-23",
            "paper_function_id":fid, "paper_name":name, "dimension_fixed":True,
            "reference_optimum_reported":opt, "noise_model":noise,
            "reference_source":"PySOA (2026), Appendix A, Tables 19-21",
            "provider":"MORP built-in PySOA Appendix A suite",
            "provider_license":"Apache-2.0 MORP implementation; original article cited",
            "validation_level":"paper-table transcription; formula-specific cross-check required",
        }
        if fid==7:
            meta["noise_policy"]="Uniform[0,1) per objective evaluation; independent seeded stream per constructed suite"
            meta["noise_seed"]=int(noise_seed)
        problems[f"PySOA-F{fid:02d}"]=ContinuousProblem(
            name=f"PySOA-F{fid:02d}",dimension=dim,lower_bound=lo,upper_bound=hi,
            objective=objective,optimum=opt,family="PySOA Classical",metadata=meta)
    return problems


def pysoa_classical_manifest() -> list[dict]:
    return [{"function_id":fid,"name":name,"dimension":dim,"lower":lo,"upper":hi,
             "reported_optimum":opt,"noise_model":noise}
            for fid,name,dim,lo,hi,opt,_,noise in _PAPER_SPECS]
