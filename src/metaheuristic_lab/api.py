from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired, friedman_test

ROOT = Path(__file__).resolve().parents[2]
app = FastAPI(title="MORP API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class EvalRequest(BaseModel):
    dimension: int = Field(default=30, ge=1, le=10000)
    x: list[float]


class PairRequest(BaseModel):
    a: list[float]
    b: list[float]


class FriedmanRequest(BaseModel):
    samples: list[list[float]]


class ExperimentRequest(BaseModel):
    algorithms: list[str] = Field(min_length=1)
    benchmarks: list[str] = Field(min_length=1)
    dimension: int = Field(default=30, ge=1, le=10000)
    runs: int = Field(default=5, ge=1, le=1000)
    max_evals: int = Field(default=15000, ge=1, le=10_000_000)
    population_size: int = Field(default=30, ge=2, le=10000)
    seed: int = 2026
    experiment_name: str = Field(default="experiment", min_length=1, max_length=64)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/api/v1/meta")
def meta():
    return json.loads((ROOT / "configs/project.json").read_text(encoding="utf-8"))


@app.get("/api/v1/algorithms")
def algorithms():
    return [
        {
            "name": item.name,
            "family": item.family,
            "description": item.description,
            "role": item.role,
        }
        for item in get_algorithm_registry().list()
    ]


@app.get("/api/v1/benchmarks")
def benchmarks(dimension: int = 30):
    if not 1 <= dimension <= 10000:
        raise HTTPException(400, "dimension must be 1..10000")
    return [
        {
            "name": problem.name,
            "dimension": problem.dimension,
            "family": problem.family,
            "lower_bound": problem.lower_bound if isinstance(problem.lower_bound, (int, float)) else list(problem.lower_bound),
            "upper_bound": problem.upper_bound if isinstance(problem.upper_bound, (int, float)) else list(problem.upper_bound),
            "optimum": problem.optimum,
        }
        for problem in get_benchmark_registry(dimension).values()
    ]


@app.post("/api/v1/benchmarks/{name}/evaluate")
def evaluate(name: str, req: EvalRequest):
    registry = get_benchmark_registry(req.dimension)
    if name not in registry:
        raise HTTPException(404, "Unknown benchmark")
    try:
        return {"benchmark": name, "fitness": registry[name].evaluate(req.x)}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/experiments/run")
def run_experiment(req: ExperimentRequest):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    destination = ROOT / "results" / req.experiment_name
    try:
        return run_experiment_suite(
            algorithm_names=req.algorithms,
            benchmark_names=req.benchmarks,
            dimension=req.dimension,
            runs=req.runs,
            max_evals=req.max_evals,
            population_size=req.population_size,
            base_seed=req.seed,
            output_dir=destination,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/statistics/wilcoxon")
def stats_wilcoxon(req: PairRequest):
    try:
        return wilcoxon_paired(req.a, req.b)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/statistics/friedman")
def stats_friedman(req: FriedmanRequest):
    try:
        return friedman_test(*req.samples)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/engineering/catalog")
def engineering_catalog():
    return json.loads(
        (ROOT / "src/metaheuristic_lab/engineering/catalog.json").read_text(encoding="utf-8")
    )
