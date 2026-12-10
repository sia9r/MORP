# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-DA6E96434329ECB6

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class RealCodedGeneticAlgorithm(OptimizationAlgorithm):
    minimum_population_size = 2

    """Real-coded GA using tournament selection, BLX-alpha crossover and Gaussian mutation."""

    name = "GA"
    family = "evolutionary"
    description = "Real-coded genetic algorithm with elitism, tournament selection, blend crossover and Gaussian mutation."

    def __init__(
        self,
        population_size: int = 30,
        crossover_rate: float = 0.9,
        mutation_rate: float = 0.05,
        mutation_sigma: float = 0.1,
        blend_alpha: float = 0.5,
    ) -> None:
        if population_size < 2:
            raise ValueError("population_size must be >= 2 for GA")
        if not 0 <= crossover_rate <= 1:
            raise ValueError("crossover_rate must be in [0, 1]")
        if not 0 <= mutation_rate <= 1:
            raise ValueError("mutation_rate must be in [0, 1]")
        if not np.isfinite(mutation_sigma) or mutation_sigma < 0:
            raise ValueError("mutation_sigma must be finite and >= 0")
        if not np.isfinite(blend_alpha) or blend_alpha < 0:
            raise ValueError("blend_alpha must be finite and >= 0")
        self.population_size = int(population_size)
        self.crossover_rate = float(crossover_rate)
        self.mutation_rate = float(mutation_rate)
        self.mutation_sigma = float(mutation_sigma)
        self.blend_alpha = float(blend_alpha)

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 2:
            raise ValueError("GA requires max_evals >= 2")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        span = hi - lo
        count = min(self.population_size, max_evals)
        if count < 2:
            raise ValueError("GA requires at least two individuals")
        population = rng.uniform(lo, hi, size=(count, problem.dimension))
        fitness = np.empty(count, dtype=float)
        best_x = None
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
            "best_so_far": best_f,
            "population_diversity": normalized_population_diversity(population, lo, hi),
        })

        def tournament() -> np.ndarray:
            size = min(3, count)
            candidates = rng.choice(count, size=size, replace=False)
            winner = int(candidates[np.argmin(fitness[candidates])])
            return population[winner].copy()

        while evaluator.remaining:
            elite_index = int(np.argmin(fitness))
            next_population = [population[elite_index].copy()]
            next_fitness = [float(fitness[elite_index])]
            while evaluator.remaining and len(next_population) < count:
                parent_a = tournament()
                parent_b = tournament()
                if rng.random() < self.crossover_rate:
                    low = np.minimum(parent_a, parent_b)
                    high = np.maximum(parent_a, parent_b)
                    width = high - low
                    child = rng.uniform(
                        low - self.blend_alpha * width,
                        high + self.blend_alpha * width,
                    )
                else:
                    child = parent_a.copy()

                mutation_mask = rng.random(problem.dimension) < self.mutation_rate
                if np.any(mutation_mask) and self.mutation_sigma > 0:
                    child[mutation_mask] += rng.normal(
                        0.0, self.mutation_sigma * span[mutation_mask],
                        size=int(np.sum(mutation_mask)),
                    )
                child = np.clip(child, lo, hi)
                value = evaluator.evaluate(child)
                next_population.append(child)
                next_fitness.append(float(value))
                if value < best_f:
                    best_f, best_x = float(value), child.copy()

                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    snapshot = np.asarray(next_population, dtype=float)
                    point = {
                        "nfe": evaluator.nfe,
                        "best_so_far": float(best_f),
                        "population_diversity": normalized_population_diversity(snapshot, lo, hi),
                    }
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

            population = np.asarray(next_population, dtype=float)
            fitness = np.asarray(next_fitness, dtype=float)

        assert best_x is not None
        return OptimizationResult(
            best_x, best_f, evaluator.nfe, perf_counter() - start, trace,
            seed, self.name, problem.name,
            metadata={
                "population_size": count,
                "crossover_rate": self.crossover_rate,
                "mutation_rate": self.mutation_rate,
                "mutation_sigma": self.mutation_sigma,
                "blend_alpha": self.blend_alpha,
                "selection": "tournament (k=3)",
                "crossover": "BLX-alpha",
                "mutation": "Gaussian",
            },
        )
