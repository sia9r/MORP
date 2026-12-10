# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
"""Reusable, documented continuous-optimization operators for Algorithm Studio."""
from __future__ import annotations

import numpy as np
from scipy.stats import qmc


def initialize(method: str, size: int, lower: np.ndarray, upper: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    lower=np.asarray(lower,float); upper=np.asarray(upper,float); d=lower.size
    if size<1: raise ValueError("size must be positive")
    if method=="uniform_random": unit=rng.random((size,d))
    elif method=="latin_hypercube": unit=qmc.LatinHypercube(d=d,seed=int(rng.integers(0,2**32-1))).random(size)
    elif method=="sobol":
        engine=qmc.Sobol(d=d,scramble=True,seed=int(rng.integers(0,2**32-1)))
        unit=engine.random_base2(m=int(np.ceil(np.log2(size))))[:size]
    elif method=="halton": unit=qmc.Halton(d=d,scramble=True,seed=int(rng.integers(0,2**32-1))).random(size)
    elif method=="opposition_based":
        base=rng.random((size,d)); opposite=1-base; unit=np.vstack([base,opposite])
    elif method=="chaotic_logistic":
        state=rng.uniform(.1,.9,d); rows=[]
        for _ in range(size): state=4*state*(1-state); rows.append(state.copy())
        unit=np.asarray(rows)
    elif method=="good_point_set":
        # Rank-1 lattice design with a dimension-dependent generating vector.
        generator=np.arange(1,d+1,dtype=float)*np.sqrt(2); unit=np.mod(np.outer(np.arange(size),generator),1.0)
    elif method=="orthogonal":
        # A reproducible two-level orthogonal-style design; repeats as needed.
        levels=np.array(list(np.ndindex(*(2,)*d)),dtype=float)
        idx=np.arange(size)%len(levels); unit=levels[idx]
        unit=np.clip(unit+rng.uniform(0,1e-8,unit.shape),0,1)
    else: raise ValueError(f"Unsupported initialization method: {method}")
    return lower+(upper-lower)*unit


def select_index(method: str, fitness: np.ndarray, rng: np.random.Generator, tournament_size: int=3) -> int:
    values=np.asarray(fitness,float); n=len(values)
    if n==0: raise ValueError("fitness cannot be empty")
    if method=="random": return int(rng.integers(n))
    if method=="tournament":
        candidates=rng.integers(0,n,size=min(max(2,tournament_size),n)); return int(candidates[np.argmin(values[candidates])])
    if method=="roulette_wheel":
        shifted=values-np.min(values); weights=1/(1+shifted); probs=weights/weights.sum(); return int(rng.choice(n,p=probs))
    if method=="rank":
        ranks=np.empty(n); ranks[np.argsort(values)]=np.arange(n,0,-1); return int(rng.choice(n,p=ranks/ranks.sum()))
    if method in {"truncation","elitist"}: return int(np.argmin(values))
    raise ValueError(f"Unsupported selection method: {method}")


def mutate(method: str, vector: np.ndarray, lower: np.ndarray, upper: np.ndarray,
           rng: np.random.Generator, *, scale: float=.1, polynomial_eta: float=20.0) -> np.ndarray:
    x=np.asarray(vector,float).copy(); span=np.asarray(upper,float)-np.asarray(lower,float)
    if method=="gaussian": x+=rng.normal(0,scale*span)
    elif method=="uniform_reset":
        mask=rng.random(x.size)<scale; x[mask]=rng.uniform(lower[mask],upper[mask])
    elif method=="polynomial":
        u=rng.random(x.size); delta=np.where(u<.5,(2*u)**(1/(polynomial_eta+1))-1,1-(2*(1-u))**(1/(polynomial_eta+1)))
        x+=delta*span
    elif method=="differential":
        x+=rng.normal(0,scale,x.size)*span
    elif method=="bit_flip":
        x=np.where(rng.random(x.size)<scale,lower+upper-x,x)
    else: raise ValueError(f"Unsupported mutation method: {method}")
    return x


def repair(method: str, vector: np.ndarray, lower: np.ndarray, upper: np.ndarray,
           rng: np.random.Generator) -> np.ndarray:
    x=np.asarray(vector,float).copy(); lo=np.asarray(lower,float); hi=np.asarray(upper,float); span=hi-lo
    if method=="clip": return np.clip(x,lo,hi)
    if method=="reflect":
        y=np.mod(x-lo,2*span); return lo+np.where(y<=span,y,2*span-y)
    if method=="periodic": return lo+np.mod(x-lo,span)
    if method=="random_repair":
        mask=(x<lo)|(x>hi); x[mask]=rng.uniform(lo[mask],hi[mask]); return x
    if method=="resample":
        mask=(x<lo)|(x>hi); x[mask]=rng.uniform(lo[mask],hi[mask]); return x
    raise ValueError(f"Unsupported boundary method: {method}")
