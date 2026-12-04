import csv
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.algorithms.particle_swarm import ParticleSwarmOptimization
from metaheuristic_lab.algorithms.random_search import RandomSearch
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


def test_algorithm_registry_has_three_methods():
    registry = get_algorithm_registry()
    assert set(registry.names()) == {"RandomSearch", "PSO", "DE"}
    assert registry.create("PSO", population_size=6).name == "PSO"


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
        "runs.csv", "convergence.csv", "summary.csv", "experiment_config.json"
    }
    with (tmp_path / "runs.csv").open(encoding="utf-8-sig") as f:
        assert len(list(csv.DictReader(f))) == 12
    config = json.loads((tmp_path / "experiment_config.json").read_text())
    assert config["seed_policy"].startswith("same seed sequence")


def test_api_lists_algorithms_and_runs_small_experiment(tmp_path, monkeypatch):
    # The endpoint writes to the project results directory; use a unique test slug.
    algorithms = client.get("/api/v1/algorithms")
    assert algorithms.status_code == 200
    assert {item["name"] for item in algorithms.json()} == {"RandomSearch", "PSO", "DE"}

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
