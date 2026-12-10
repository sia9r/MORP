# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-FB0020E21FF36684

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult
from metaheuristic_lab.core.diversity import normalized_population_diversity


class DifferentialEvolution(OptimizationAlgorithm):
    minimum_population_size = 4

    """DE/rand/1/bin with greedy one-to-one selection."""

    name = "DE"
    family = "evolutionary"
    description = "Differential Evolution using rand/1/bin mutation and crossover."

    def __init__(self, population_size: int = 30, differential_weight: float = 0.5,
                 crossover_rate: float = 0.9) -> None:
        if population_size < 4:
            raise ValueError("population_size must be >= 4 for DE/rand/1")
        if not 0 < differential_weight <= 2:
            raise ValueError("differential_weight must be in (0, 2]")
        if not 0 <= crossover_rate <= 1:
            raise ValueError("crossover_rate must be in [0, 1]")
        self.population_size = population_size
        self.differential_weight = differential_weight
        self.crossover_rate = crossover_rate

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 4:
            raise ValueError("DE/rand/1 requires max_evals >= 4")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        count = min(self.population_size, max_evals)
        if count < 4:
            raise ValueError("DE/rand/1 requires at least four population members")

        population = rng.uniform(lo, hi, size=(count, problem.dimension))
        fitness = np.empty(count, dtype=float)
        best_x: np.ndarray | None = None
        best_f = float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()

        for i in range(count):
            fitness[i] = evaluator.evaluate(population[i])
            if fitness[i] < best_f:
                best_f, best_x = float(fitness[i]), population[i].copy()
        trace.append({
            "nfe": evaluator.nfe,
            "best_so_far": float(best_f),
            "population_diversity": normalized_population_diversity(population, lo, hi),
        })

        while evaluator.remaining:
            for i in range(count):
                if not evaluator.remaining:
                    break
                candidates = np.delete(np.arange(count), i)
                a, b, c = rng.choice(candidates, size=3, replace=False)
                mutant = population[a] + self.differential_weight * (population[b] - population[c])
                mutant = np.clip(mutant, lo, hi)
                mask = rng.random(problem.dimension) < self.crossover_rate
                mask[rng.integers(problem.dimension)] = True
                trial = np.where(mask, mutant, population[i])
                trial_fitness = evaluator.evaluate(trial)

                if trial_fitness <= fitness[i]:
                    population[i] = trial
                    fitness[i] = trial_fitness
                if fitness[i] < best_f:
                    best_f, best_x = float(fitness[i]), population[i].copy()

                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = {
                        "nfe": evaluator.nfe,
                        "best_so_far": float(best_f),
                        "population_diversity": normalized_population_diversity(population, lo, hi),
                    }
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

        assert best_x is not None
        return OptimizationResult(
            best_x, best_f, evaluator.nfe, perf_counter() - start,
            trace, seed, self.name, problem.name,
            metadata={
                "population_size": count,
                "differential_weight": self.differential_weight,
                "crossover_rate": self.crossover_rate,
                "strategy": "DE/rand/1/bin",
            },
        )
