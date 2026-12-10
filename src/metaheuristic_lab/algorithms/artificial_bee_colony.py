# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-5326487491EE4AA1

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class ArtificialBeeColony(OptimizationAlgorithm):
    minimum_population_size = 2

    """Artificial Bee Colony (ABC) with employed, onlooker and scout phases."""

    name = "ABC"
    family = "swarm"
    description = "Artificial Bee Colony with greedy food-source replacement and abandonment scouts."

    def __init__(self, population_size: int = 30, abandonment_limit: int = 100) -> None:
        if population_size < 2:
            raise ValueError("population_size must be >= 2 for ABC")
        if abandonment_limit < 1:
            raise ValueError("abandonment_limit must be >= 1")
        self.population_size = int(population_size)
        self.abandonment_limit = int(abandonment_limit)

    @staticmethod
    def _selection_probabilities(fitness: np.ndarray) -> np.ndarray:
        # Rank-stable inverse-distance weights work for positive, negative and zero objectives.
        shifted = np.maximum(fitness - float(np.min(fitness)), 0.0)
        weights = 1.0 / (1.0 + shifted)
        total = float(np.sum(weights))
        return weights / total if total > 0 and np.isfinite(total) else np.full(
            len(fitness), 1.0 / len(fitness)
        )

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 2:
            raise ValueError("ABC requires max_evals >= 2")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        count = min(self.population_size, max_evals)
        positions = rng.uniform(lo, hi, size=(count, problem.dimension))
        fitness = np.empty(count, dtype=float)
        trials = np.zeros(count, dtype=int)
        best_x = None
        best_f = float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()

        for i in range(count):
            fitness[i] = evaluator.evaluate(positions[i])
            if fitness[i] < best_f:
                best_f, best_x = float(fitness[i]), positions[i].copy()
        trace.append({
            "nfe": evaluator.nfe,
            "best_so_far": best_f,
            "population_diversity": normalized_population_diversity(positions, lo, hi),
        })

        def try_food_source(index: int) -> None:
            nonlocal best_x, best_f
            peers = np.delete(np.arange(count), index)
            peer = int(rng.choice(peers))
            coordinate = int(rng.integers(problem.dimension))
            phi = rng.uniform(-1.0, 1.0)
            candidate = positions[index].copy()
            candidate[coordinate] += phi * (
                positions[index, coordinate] - positions[peer, coordinate]
            )
            candidate = np.clip(candidate, lo, hi)
            value = evaluator.evaluate(candidate)
            if value < fitness[index]:
                positions[index] = candidate
                fitness[index] = value
                trials[index] = 0
            else:
                trials[index] += 1
            if value < best_f:
                best_f, best_x = float(value), candidate.copy()

        while evaluator.remaining:
            for i in range(count):
                if not evaluator.remaining:
                    break
                try_food_source(i)

            if evaluator.remaining:
                probabilities = self._selection_probabilities(fitness)
                for _ in range(count):
                    if not evaluator.remaining:
                        break
                    selected = int(rng.choice(count, p=probabilities))
                    try_food_source(selected)

            if evaluator.remaining:
                abandoned = np.flatnonzero(trials >= self.abandonment_limit)
                for index in abandoned:
                    if not evaluator.remaining:
                        break
                    candidate = rng.uniform(lo, hi, size=problem.dimension)
                    value = evaluator.evaluate(candidate)
                    positions[index] = candidate
                    fitness[index] = value
                    trials[index] = 0
                    if value < best_f:
                        best_f, best_x = float(value), candidate.copy()

            if evaluator.nfe % interval == 0 or not evaluator.remaining:
                point = {
                    "nfe": evaluator.nfe,
                    "best_so_far": float(best_f),
                    "population_diversity": normalized_population_diversity(positions, lo, hi),
                }
                trace.append(point)
                if progress_callback:
                    progress_callback({**point, "max_evals": max_evals})

        assert best_x is not None
        return OptimizationResult(
            best_x, best_f, evaluator.nfe, perf_counter() - start, trace,
            seed, self.name, problem.name,
            metadata={
                "population_size": count,
                "abandonment_limit": self.abandonment_limit,
                "variant": "employed/onlooker/scout ABC",
            },
        )
