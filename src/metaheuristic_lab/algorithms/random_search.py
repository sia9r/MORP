# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-90F50096B3FD137A

from __future__ import annotations

from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class RandomSearch(OptimizationAlgorithm):
    """Uniform random search; intended as a smoke-test and simple baseline."""

    name = "RandomSearch"
    family = "baseline"
    description = "Uniform random sampling over the bounded search space."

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
        best_x: np.ndarray | None = None
        best_f = float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()

        while evaluator.remaining:
            x = rng.uniform(lo, hi)
            fitness = evaluator.evaluate(x)
            if fitness < best_f:
                best_x, best_f = x.copy(), fitness

            if evaluator.nfe == 1 or evaluator.nfe % interval == 0 or not evaluator.remaining:
                point = {
                    "nfe": evaluator.nfe,
                    "best_so_far": float(best_f),
                    "population_diversity": None,
                }
                trace.append(point)
                if progress_callback:
                    progress_callback({**point, "max_evals": max_evals})

        assert best_x is not None
        return OptimizationResult(
            best_x, best_f, evaluator.nfe, perf_counter() - start, trace,
            seed, self.name, problem.name,
        )
