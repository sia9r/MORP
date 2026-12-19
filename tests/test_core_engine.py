# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-C7ABC980CF566109

import csv
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.algorithms.particle_swarm import ParticleSwarmOptimization
from metaheuristic_lab.algorithms.random_search import RandomSearch
from metaheuristic_lab.algorithms.grey_wolf import GreyWolfOptimizer
from metaheuristic_lab.algorithms.whale_optimization import WhaleOptimizationAlgorithm
from metaheuristic_lab.algorithms.artificial_bee_colony import ArtificialBeeColony
from metaheuristic_lab.algorithms.genetic_algorithm import RealCodedGeneticAlgorithm
from metaheuristic_lab.algorithms.simulated_annealing import SimulatedAnnealing
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.core.evaluation import EvaluationBudgetExceeded, ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.api import app

client = TestClient(app)


def test_per_coordinate_bounds():
    problem = ContinuousProblem("Box", 3, [-1, -2, -3], [1, 2, 3], lambda x: float(np.sum(x*x)))
    lo, hi = problem.bounds()
    assert np.allclose(lo, [-1, -2, -3])
    assert np.allclose(hi, [1, 2, 3])


def test_problem_rejects_bad_objective_output():
    problem = ContinuousProblem("Bad", 2, -1, 1, lambda x: np.array([1.0, 2.0]))
    with pytest.raises(ValueError, match="scalar"):
        problem.evaluate([0.0, 0.0])


def test_evaluator_enforces_exact_budget():
    problem = get_benchmark_registry(3)["Sphere"]
    evaluator = ObjectiveEvaluator(problem, 2)
    evaluator.evaluate([0, 0, 0])
    evaluator.evaluate([1, 1, 1])
    assert evaluator.nfe == 2
    assert evaluator.remaining == 0
    with pytest.raises(EvaluationBudgetExceeded):
        evaluator.evaluate([0, 0, 0])


@pytest.mark.parametrize("algorithm", [
    RandomSearch(),
    ParticleSwarmOptimization(population_size=8),
    DifferentialEvolution(population_size=8),
    GreyWolfOptimizer(population_size=8),
    WhaleOptimizationAlgorithm(population_size=8),
    ArtificialBeeColony(population_size=8),
    RealCodedGeneticAlgorithm(population_size=8),
    SimulatedAnnealing(),
])
def test_algorithms_are_reproducible_and_respect_nfe(algorithm):
    problem = get_benchmark_registry(5)["Sphere"]
    first = algorithm.optimize(problem, seed=123, max_evals=137)
    second = algorithm.optimize(problem, seed=123, max_evals=137)
    assert first.nfe == 137
    assert second.nfe == 137
    assert first.best_fitness == second.best_fitness
    assert np.array_equal(first.best_position, second.best_position)
    assert all(point["best_so_far"] >= first.best_fitness - 1e-12 for point in first.convergence)
    lower, upper = problem.bounds()
    assert np.all(first.best_position >= lower)
    assert np.all(first.best_position <= upper)


def test_algorithm_registry_has_twenty_builtin_methods():
    registry = get_algorithm_registry(discover_plugins=False)
    assert set(registry.names()) == {
        "RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA",
        "FA", "BA", "SCA", "HS", "CS", "MFO", "SSA", "ALO",
        "HSO", "BPBO", "DMOA", "SO", "HO", "MSA", "POA", "GFA", "KLA",
        "TS", "COVIDOA", "xSCMA-ES", "PySOA"
    }
    assert registry.create("PSO", population_size=6).name == "PSO"
    assert registry.create("GWO", population_size=6).name == "GWO"
    assert registry.create("FA", population_size=6).name == "FA"


def test_batch_experiment_exports_all_files(tmp_path):
    result = run_experiment_suite(
        algorithm_names=["RandomSearch", "PSO", "DE"],
        benchmark_names=["Sphere", "Rastrigin"],
        dimension=5,
        runs=2,
        max_evals=80,
        population_size=8,
        base_seed=7,
        output_dir=tmp_path,
    )
    assert result["total_runs"] == 12
    assert set(result["files"]) == {
        "runs.csv", "convergence.csv", "summary.csv", "experiment_config.json", "provenance.json"
    }
    provenance = json.loads((tmp_path / "provenance.json").read_text(encoding="utf-8"))
    assert provenance["artifact"]["file_count"] == 4
    assert len(provenance["artifact"]["merkle_root"]) == 64
    with (tmp_path / "runs.csv").open(encoding="utf-8-sig") as f:
        assert len(list(csv.DictReader(f))) == 12
    config = json.loads((tmp_path / "experiment_config.json").read_text())
    assert config["seed_policy"].startswith("same seed sequence")


def test_api_lists_algorithms_and_runs_small_experiment(tmp_path, monkeypatch):
    # The endpoint writes to the project results directory; use a unique test slug.
    algorithms = client.get("/api/v1/algorithms")
    assert algorithms.status_code == 200
    assert {item["name"] for item in algorithms.json()} >= {
        "RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA"
    }

    response = client.post("/api/v1/experiments/run", json={
        "algorithms": ["PSO", "DE"],
        "benchmarks": ["Sphere"],
        "dimension": 3,
        "runs": 1,
        "max_evals": 20,
        "population_size": 5,
        "seed": 12,
        "experiment_name": "test_core_engine_tmp",
    })
    assert response.status_code == 200
    assert response.json()["total_runs"] == 2


def test_batch_runner_emits_run_and_nfe_progress(tmp_path):
    events = []
    result = run_experiment_suite(
        algorithm_names=["RandomSearch"],
        benchmark_names=["Sphere"],
        dimension=3,
        runs=1,
        max_evals=25,
        population_size=6,
        base_seed=5,
        output_dir=tmp_path,
        progress_callback=events.append,
    )
    event_types = {event["event"] for event in events}
    assert {"run_started", "optimizer_progress", "run_completed"}.issubset(event_types)
    assert result["total_runs"] == 1
    assert max(event.get("nfe", 0) for event in events) == 25


def test_background_job_manager_completes_and_persists(tmp_path):
    import time
    from metaheuristic_lab.experiments.jobs import ExperimentJobManager

    manager = ExperimentJobManager(tmp_path)
    job = manager.start({
        "algorithms": ["RandomSearch", "PSO"],
        "benchmarks": ["Sphere"],
        "dimension": 3,
        "runs": 1,
        "max_evals": 30,
        "population_size": 5,
        "seed": 42,
        "experiment_name": "job_test",
        "success_tolerance": 1e-8,
    })
    job_id = job["job_id"]
    deadline = time.time() + 15
    latest = job
    while time.time() < deadline:
        latest = manager.get(job_id)
        if latest["status"] in {"completed", "failed"}:
            break
        time.sleep(0.05)
    assert latest["status"] == "completed", latest.get("error")
    assert latest["progress_percent"] == 100.0
    assert latest["completed_runs"] == 2
    assert manager.file_path(job_id, "runs.csv").is_file()
    assert manager.file_path(job_id, "../pyproject.toml") is None
    assert (tmp_path / "results" / f"job_test_{job_id}" / "job_status.json").is_file()
    restarted_manager = ExperimentJobManager(tmp_path)
    assert restarted_manager.get(job_id)["status"] == "completed"


def test_batch_runner_executes_all_eight_builtins(tmp_path):
    algorithms = ["RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA"]
    result = run_experiment_suite(
        algorithm_names=algorithms,
        benchmark_names=["Sphere"],
        dimension=3,
        runs=1,
        max_evals=35,
        population_size=6,
        base_seed=101,
        output_dir=tmp_path,
    )
    assert result["total_runs"] == 8
    with (tmp_path / "runs.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert {row["base_algorithm"] for row in rows} == set(algorithms)
    assert all(int(row["nfe"]) == 35 for row in rows)
