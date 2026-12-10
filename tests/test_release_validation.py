# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-TESTS-0120

from __future__ import annotations

import inspect
import math

import numpy as np
import pytest

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.provenance import verify_manifest
from metaheuristic_lab.validation.release_audit import run_release_audit


@pytest.fixture(scope="module")
def builtin_catalogs():
    return (
        get_algorithm_registry(discover_plugins=False),
        get_benchmark_registry(3, discover_plugins=False),
    )


@pytest.mark.parametrize("benchmark_name", [
    "Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Griewank", "Schwefel",
    "Zakharov", "Levy", "Dixon-Price", "Styblinski-Tang", "Sum Squares",
    "Bent Cigar", "Discus", "Salomon", "Alpine 1", "HappyCat", "Elliptic",
])
def test_every_classical_declared_optimum_is_in_bounds_and_matches_metadata(
    builtin_catalogs, benchmark_name
):
    _, problems = builtin_catalogs
    problem = problems[benchmark_name]
    optimum = np.asarray(problem.metadata["optimum_vector"], dtype=float)
    lower, upper = problem.bounds()
    assert optimum.shape == (problem.dimension,)
    assert np.all(np.isfinite(optimum))
    assert np.all(optimum >= lower)
    assert np.all(optimum <= upper)
    assert problem.evaluate(optimum) == pytest.approx(problem.optimum, rel=1e-9, abs=1e-9)


@pytest.mark.parametrize("algorithm_name", [
    "RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA",
])
@pytest.mark.parametrize("benchmark_name", [
    "Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Griewank", "Schwefel",
    "Zakharov", "Levy", "Dixon-Price", "Styblinski-Tang", "Sum Squares",
    "Bent Cigar", "Discus", "Salomon", "Alpine 1", "HappyCat", "Elliptic",
])
def test_all_builtin_optimizer_benchmark_pairs_obey_result_contract(
    builtin_catalogs, algorithm_name, benchmark_name
):
    algorithms, problems = builtin_catalogs
    factory = algorithms.factory(algorithm_name)
    kwargs = (
        {"population_size": 5}
        if "population_size" in inspect.signature(factory).parameters
        else {}
    )
    problem = problems[benchmark_name]
    result = algorithms.create(algorithm_name, **kwargs).optimize(
        problem, seed=712, max_evals=32
    )

    lower, upper = problem.bounds()
    assert result.nfe == 32
    assert result.algorithm == algorithm_name
    assert result.problem == benchmark_name
    assert result.seed == 712
    assert math.isfinite(result.runtime_seconds) and result.runtime_seconds >= 0
    assert result.best_fitness >= problem.optimum - 1e-9 * max(1.0, abs(problem.optimum))
    assert result.best_position.shape == (problem.dimension,)
    assert np.all(result.best_position >= lower - 1e-10)
    assert np.all(result.best_position <= upper + 1e-10)
    assert math.isfinite(result.best_fitness)
    assert problem.evaluate(result.best_position) == pytest.approx(
        result.best_fitness, rel=1e-9, abs=1e-9
    )
    assert result.convergence
    nfe = [row["nfe"] for row in result.convergence]
    best = [row["best_so_far"] for row in result.convergence]
    assert nfe[-1] == 32
    assert nfe == sorted(nfe)
    assert all(1 <= value <= 32 for value in nfe)
    assert all(math.isfinite(value) for value in best)
    assert all(right <= left + 1e-9 for left, right in zip(best, best[1:]))
    assert best[-1] == pytest.approx(result.best_fitness, rel=1e-9, abs=1e-9)


@pytest.mark.parametrize("algorithm_name", [
    "RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA",
])
@pytest.mark.parametrize("benchmark_name", ["Sphere", "Rastrigin", "Rosenbrock"])
def test_fixed_seed_repeats_are_bitwise_reproducible(
    builtin_catalogs, algorithm_name, benchmark_name
):
    algorithms, problems = builtin_catalogs
    factory = algorithms.factory(algorithm_name)
    kwargs = (
        {"population_size": 5}
        if "population_size" in inspect.signature(factory).parameters
        else {}
    )
    problem = problems[benchmark_name]
    first = algorithms.create(algorithm_name, **kwargs).optimize(
        problem, seed=991, max_evals=32
    )
    second = algorithms.create(algorithm_name, **kwargs).optimize(
        problem, seed=991, max_evals=32
    )
    assert np.array_equal(first.best_position, second.best_position)
    assert first.best_fitness == second.best_fitness
    assert first.convergence == second.convergence


def test_release_audit_writes_machine_readable_report_and_integrity_manifest(tmp_path):
    output = tmp_path / "release-audit"
    report = run_release_audit(
        dimension=3, max_evals=32, seed=17, population_size=5, output_dir=output
    )
    assert report["status"] == "passed"
    assert report["summary"] == {
        "benchmark_count": 17,
        "algorithm_count": 8,
        "optimum_checks": 17,
        "optimizer_matrix_checks": 136,
        "determinism_checks": 24,
        "total_checks": 177,
        "passed_checks": 177,
        "failed_checks": 0,
    }
    assert (output / "release_audit.json").is_file()
    assert (output / "release_audit.md").is_file()
    verified = verify_manifest(output)
    assert verified["integrity_valid"] is True
    assert verified["manifest"]["project"]["version"] == "0.20.0"


def test_release_audit_rejects_invalid_protocol_parameters():
    with pytest.raises(ValueError, match="dimension"):
        run_release_audit(dimension=1)
    with pytest.raises(ValueError, match="max_evals"):
        run_release_audit(max_evals=4)
    with pytest.raises(ValueError, match="seed"):
        run_release_audit(seed=-1)
