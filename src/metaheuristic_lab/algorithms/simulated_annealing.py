# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-94B8A26AB9281AD3

from __future__ import annotations

from math import exp
from time import perf_counter

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class SimulatedAnnealing(OptimizationAlgorithm):
    minimum_population_size = 1

    """Bounded simulated annealing with geometric cooling and Gaussian proposals."""

    name = "SA"
    family = "trajectory"
    description = "Single-solution simulated annealing with Gaussian neighbourhood proposals and geometric cooling."

    def __init__(
        self,
        initial_temperature: float = 1.0,
        cooling_rate: float = 0.995,
        step_scale: float = 0.1,
    ) -> None:
        if not np.isfinite(initial_temperature) or initial_temperature <= 0:
            raise ValueError("initial_temperature must be finite and > 0")
        if not np.isfinite(cooling_rate) or not 0 < cooling_rate < 1:
            raise ValueError("cooling_rate must be in (0, 1)")
        if not np.isfinite(step_scale) or step_scale <= 0:
            raise ValueError("step_scale must be finite and > 0")
        self.initial_temperature = float(initial_temperature)
        self.cooling_rate = float(cooling_rate)
        self.step_scale = float(step_scale)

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
        current = rng.uniform(lo, hi, size=problem.dimension)
        current_f = evaluator.evaluate(current)
        best_x = current.copy()
        best_f = float(current_f)
        temperature = self.initial_temperature
        trace: list[dict[str, float | int | None]] = [{
            "nfe": evaluator.nfe,
            "best_so_far": best_f,
            "population_diversity": None,
        }]
        interval = max(1, max_evals // 100)
        start = perf_counter()

        while evaluator.remaining:
            candidate = np.clip(
                current + rng.normal(0.0, self.step_scale * span, size=problem.dimension),
                lo, hi,
            )
            candidate_f = evaluator.evaluate(candidate)
            delta = float(candidate_f - current_f)
            if delta <= 0:
                accept = True
            else:
                exponent = -delta / max(temperature, np.finfo(float).tiny)
                accept = rng.random() < exp(max(-745.0, exponent))
            if accept:
                current, current_f = candidate, float(candidate_f)
            if candidate_f < best_f:
                best_f, best_x = float(candidate_f), candidate.copy()
            temperature *= self.cooling_rate

            if evaluator.nfe % interval == 0 or not evaluator.remaining:
                point = {
                    "nfe": evaluator.nfe,
                    "best_so_far": float(best_f),
                    "population_diversity": None,
                }
                trace.append(point)
                if progress_callback:
                    progress_callback({**point, "max_evals": max_evals})

        return OptimizationResult(
            best_x, best_f, evaluator.nfe, perf_counter() - start, trace,
            seed, self.name, problem.name,
            metadata={
                "initial_temperature": self.initial_temperature,
                "cooling_rate": self.cooling_rate,
                "step_scale": self.step_scale,
                "neighbourhood": "Gaussian",
                "cooling_schedule": "geometric",
            },
        )
