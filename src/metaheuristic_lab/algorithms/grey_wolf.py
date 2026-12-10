# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-DD937C4B6A4CF548

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class GreyWolfOptimizer(OptimizationAlgorithm):
    minimum_population_size = 3

    """Canonical Grey Wolf Optimizer (GWO) with alpha/beta/delta leadership."""

    name = "GWO"
    family = "swarm"
    description = "Grey Wolf Optimizer using encircling, hunting and linearly reduced control parameter."

    def __init__(self, population_size: int = 30) -> None:
        if population_size < 3:
            raise ValueError("population_size must be >= 3 for GWO")
        self.population_size = int(population_size)

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 3:
            raise ValueError("GWO requires max_evals >= 3")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        count = min(self.population_size, max_evals)
        if count < 3:
            raise ValueError("GWO requires at least three wolves")
        positions = rng.uniform(lo, hi, size=(count, problem.dimension))
        fitness = np.empty(count, dtype=float)
        best_x = None
        best_f = float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()

        for i in range(count):
            fitness[i] = evaluator.evaluate(positions[i])
            if fitness[i] < best_f:
                best_f, best_x = float(fitness[i]), positions[i].copy()

        def leaders():
            order = np.argsort(fitness)
            return positions[order[:3]].copy()

        trace.append({
            "nfe": evaluator.nfe,
            "best_so_far": best_f,
            "population_diversity": normalized_population_diversity(positions, lo, hi),
        })

        while evaluator.remaining:
            alpha, beta, delta = leaders()
            a = 2.0 * (1.0 - evaluator.nfe / max_evals)
            for i in range(count):
                if not evaluator.remaining:
                    break
                x = positions[i].copy()
                candidates = []
                for leader in (alpha, beta, delta):
                    r1 = rng.random(problem.dimension)
                    r2 = rng.random(problem.dimension)
                    A = 2.0 * a * r1 - a
                    C = 2.0 * r2
                    candidates.append(leader - A * np.abs(C * leader - x))
                candidate = np.clip(np.mean(candidates, axis=0), lo, hi)
                value = evaluator.evaluate(candidate)
                positions[i] = candidate
                fitness[i] = value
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
            metadata={"population_size": count, "variant": "canonical GWO"},
        )
