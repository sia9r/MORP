from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.experiments.jobs import ExperimentJobManager
from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired, friedman_test

ROOT = Path(__file__).resolve().parents[2]
app = FastAPI(title="MORP API", version="0.3.0")
job_manager = ExperimentJobManager(ROOT)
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
    success_tolerance: float = Field(default=1e-8, ge=0)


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


def _validate_experiment_request(req: ExperimentRequest) -> None:
    if len(set(req.algorithms)) != len(req.algorithms):
        raise HTTPException(422, "algorithm selections must be unique")
    if len(set(req.benchmarks)) != len(req.benchmarks):
        raise HTTPException(422, "benchmark selections must be unique")
    known_algorithms = set(get_algorithm_registry().names())
    unknown_algorithms = sorted(set(req.algorithms) - known_algorithms)
    if unknown_algorithms:
        raise HTTPException(422, f"unknown algorithms: {', '.join(unknown_algorithms)}")
    known_benchmarks = set(get_benchmark_registry(req.dimension))
    unknown_benchmarks = sorted(set(req.benchmarks) - known_benchmarks)
    if unknown_benchmarks:
        raise HTTPException(422, f"unknown benchmarks: {', '.join(unknown_benchmarks)}")
    if "DE" in req.algorithms and req.population_size < 4:
        raise HTTPException(422, "DE/rand/1/bin requires population_size >= 4")
    if "DE" in req.algorithms and req.max_evals < 4:
        raise HTTPException(422, "DE/rand/1/bin requires max_evals >= 4")


@app.post("/api/v1/experiments/run")
def run_experiment(req: ExperimentRequest):
    _validate_experiment_request(req)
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
            success_tolerance=req.success_tolerance,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/experiments/jobs", status_code=202)
def create_experiment_job(req: ExperimentRequest):
    _validate_experiment_request(req)
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    try:
        return job_manager.start(req.model_dump())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/experiments/jobs")
def list_experiment_jobs(limit: int = 20):
    if not 1 <= limit <= 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    return job_manager.list(limit)


@app.get("/api/v1/experiments/jobs/{job_id}")
def get_experiment_job(job_id: str):
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    return state


@app.get("/api/v1/experiments/jobs/{job_id}/files/{filename}")
def download_experiment_file(job_id: str, filename: str):
    path = job_manager.file_path(job_id, filename)
    if path is None:
        raise HTTPException(404, "Experiment output file not found or job is not complete")
    return FileResponse(path, filename=filename)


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
