# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-20B472BDD51E8B72

import numpy as np

from metaheuristic_lab.algorithms.random_search import RandomSearch
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry


def test_known_optima():
    registry = get_benchmark_registry(10)
    zero = np.zeros(10)
    for name in ("Sphere", "Rastrigin", "Ackley", "Griewank"):
        assert abs(registry[name].evaluate(zero)) < 1e-8
    assert abs(registry["Rosenbrock"].evaluate(np.ones(10))) < 1e-8


def test_random_search_reproducible():
    problem = get_benchmark_registry(5)["Sphere"]
    algorithm = RandomSearch()
    first = algorithm.optimize(problem, seed=42, max_evals=100)
    second = algorithm.optimize(problem, seed=42, max_evals=100)
    assert first.best_fitness == second.best_fitness
    assert first.nfe == 100
