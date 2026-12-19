# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-19E520A5FFF76DDA

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class WhaleOptimizationAlgorithm(OptimizationAlgorithm):
    minimum_population_size = 2

    """Canonical Whale Optimization Algorithm (WOA)."""

    name = "WOA"
    family = "swarm"
    description = "Whale Optimization Algorithm with encircling, search and spiral bubble-net phases."

    def __init__(self, population_size: int = 30, spiral_constant: float = 1.0,
                 a2_start: float = -1.0, a2_end: float = -2.0) -> None:
        if population_size < 2:
            raise ValueError("population_size must be >= 2 for WOA")
        if not np.isfinite(spiral_constant) or spiral_constant <= 0:
            raise ValueError("spiral_constant must be finite and > 0")
        if not np.isfinite(a2_start) or not np.isfinite(a2_end) or a2_end > a2_start:
            raise ValueError("WOA a2 schedule must be finite and non-increasing")
        self.population_size = int(population_size)
        self.spiral_constant = float(spiral_constant)
        self.a2_start = float(a2_start)
        self.a2_end = float(a2_end)

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 2:
            raise ValueError("WOA requires max_evals >= 2")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        count = min(self.population_size, max_evals)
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
        trace.append({
            "nfe": evaluator.nfe,
            "best_so_far": best_f,
            "population_diversity": normalized_population_diversity(positions, lo, hi),
        })

        while evaluator.remaining:
            progress = evaluator.nfe / max_evals
            a = 2.0 - 2.0 * progress
            a2 = self.a2_start + (self.a2_end - self.a2_start) * progress
            for i in range(count):
                if not evaluator.remaining:
                    break
                current = positions[i].copy()
                p = rng.random()
                if p < 0.5:
                    r = rng.random(problem.dimension)
                    A = 2.0 * a * r - a
                    C = 2.0 * r
                    if np.linalg.norm(A, ord=np.inf) < 1.0:
                        assert best_x is not None
                        distance = np.abs(C * best_x - current)
                        candidate = best_x - A * distance
                    else:
                        peer = positions[int(rng.integers(count))]
                        distance = np.abs(C * peer - current)
                        candidate = peer - A * distance
                else:
                    assert best_x is not None
                    l = (a2 - 1.0) * float(rng.random()) + 1.0
                    distance = np.abs(best_x - current)
                    candidate = (
                        distance * np.exp(self.spiral_constant * l)
                        * np.cos(2.0 * np.pi * l) + best_x
                    )
                candidate = np.clip(candidate, lo, hi)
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
            metadata={
                "population_size": count,
                "spiral_constant": self.spiral_constant,
                "a2_start": self.a2_start,
                "a2_end": self.a2_end,
                "variant": "canonical WOA with explicit Table-4 a2 schedule",
            },
        )
