# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-E06108380A72AA59

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult
from metaheuristic_lab.core.diversity import normalized_population_diversity


class ParticleSwarmOptimization(OptimizationAlgorithm):
    minimum_population_size = 2

    """Canonical global-best PSO with linearly decreasing inertia."""

    name = "PSO"
    family = "swarm"
    description = "Global-best particle swarm optimization."

    def __init__(
        self,
        population_size: int = 30,
        inertia_start: float = 0.9,
        inertia_end: float = 0.4,
        cognitive: float = 2.0,
        social: float = 2.0,
    ) -> None:
        if population_size < 2:
            raise ValueError("population_size must be >= 2 for PSO")
        if not (0 <= inertia_end <= inertia_start <= 1.5):
            raise ValueError("inertia values must satisfy 0 <= end <= start <= 1.5")
        if cognitive < 0 or social < 0:
            raise ValueError("cognitive and social coefficients must be non-negative")
        self.population_size = population_size
        self.inertia_start = inertia_start
        self.inertia_end = inertia_end
        self.cognitive = cognitive
        self.social = social

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        span = hi - lo
        count = min(self.population_size, max_evals)
        positions = rng.uniform(lo, hi, size=(count, problem.dimension))
        velocities = rng.uniform(-0.1 * span, 0.1 * span, size=(count, problem.dimension))
        personal_positions = positions.copy()
        personal_fitness = np.full(count, np.inf)
        global_position: np.ndarray | None = None
        global_fitness = float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()

        for i in range(count):
            value = evaluator.evaluate(positions[i])
            personal_fitness[i] = value
            if value < global_fitness:
                global_fitness, global_position = value, positions[i].copy()
        trace.append({
            "nfe": evaluator.nfe,
            "best_so_far": float(global_fitness),
            "population_diversity": normalized_population_diversity(positions, lo, hi),
        })

        while evaluator.remaining:
            assert global_position is not None
            progress = evaluator.nfe / max_evals
            inertia = self.inertia_start + progress * (self.inertia_end - self.inertia_start)

            for i in range(count):
                if not evaluator.remaining:
                    break
                r1 = rng.random(problem.dimension)
                r2 = rng.random(problem.dimension)
                velocities[i] = (
                    inertia * velocities[i]
                    + self.cognitive * r1 * (personal_positions[i] - positions[i])
                    + self.social * r2 * (global_position - positions[i])
                )
                positions[i] = np.clip(positions[i] + velocities[i], lo, hi)
                value = evaluator.evaluate(positions[i])

                if value < personal_fitness[i]:
                    personal_fitness[i] = value
                    personal_positions[i] = positions[i].copy()
                if value < global_fitness:
                    global_fitness = value
                    global_position = positions[i].copy()

                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = {
                        "nfe": evaluator.nfe,
                        "best_so_far": float(global_fitness),
                        "population_diversity": normalized_population_diversity(positions, lo, hi),
                    }
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

        assert global_position is not None
        return OptimizationResult(
            global_position, global_fitness, evaluator.nfe, perf_counter() - start,
            trace, seed, self.name, problem.name,
            metadata={
                "population_size": count,
                "inertia_start": self.inertia_start,
                "inertia_end": self.inertia_end,
                "cognitive": self.cognitive,
                "social": self.social,
            },
        )
