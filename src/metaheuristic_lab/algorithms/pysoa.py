# SPDX-FileCopyrightText: 2026 MORP contributors
# SPDX-License-Identifier: Apache-2.0
"""MORP adapter for the published Python Snake Optimization Algorithm.

This implementation ports the public MATLAB reference implementation by
Mahmoud S. Diab et al. (PySOA, Cluster Computing, 2026). It intentionally
keeps the reference implementation's operation order and coordinate-wise
updates for reproducibility. The random-number stream will not be bit-for-bit
identical to MATLAB's RNG.
"""
from __future__ import annotations

from math import cos, exp, log10, pi
from time import perf_counter
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class PySOA(OptimizationAlgorithm):
    """Python Snake Optimization Algorithm (MATLAB-reference port).

    Parameters follow the public MATLAB ``main.m`` defaults:
    population_size=30 and max_distance=100.
    Initial positions are uniformly sampled, exactly as in the reference
    ``initialization.m``. Alternative initializers must be studied as
    separately named variants/ablations, not silently substituted here.
    """

    name = "PySOA"
    family = "bio-inspired"
    description = (
        "Published Python Snake Optimization Algorithm; MATLAB reference port "
        "with uniform-random initialization and coordinate-wise sensory updates."
    )
    minimum_population_size = 2

    def __init__(self, population_size: int = 30, max_distance: float = 100.0) -> None:
        if isinstance(population_size, bool) or int(population_size) < 2:
            raise ValueError("population_size must be >= 2")
        if not np.isfinite(max_distance) or float(max_distance) <= 0:
            raise ValueError("max_distance must be finite and > 0")
        self.population_size = int(population_size)
        self.max_distance = float(max_distance)

    @staticmethod
    def _infrared_radiation(lighting: float, temperature: float) -> float:
        """Port of Infrared_Radiation.m (including its 32 μm setting)."""
        h = 6.62607015e-34
        c = 2.998e8
        kb = 1.380649e-23 * (9.0 / 5.0)  # J/F, as in the MATLAB file
        prey_temperature_f = 104.0
        wavelength = 32.0e-6  # MATLAB source uses 32 μm (paper remark says 30 μm)
        c1 = 2.0 * h * c**2
        c2 = (h * c) / (wavelength * kb)
        transparency = temperature * lighting  # MATLAB source: multiplication
        emitted_energy = (c1 / wavelength**5) / (exp(c2 / prey_temperature_f) - 1.0)
        raw_ir = transparency * emitted_energy
        return float(1.0 + raw_ir * 9.0 / 745.4497)

    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        if max_evals < 1:
            raise ValueError("max_evals must be >= 1")

        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lower, upper = problem.bounds()
        count = min(self.population_size, max_evals)
        dimension = problem.dimension

        # Original MATLAB initialization.m: rand(N,D) .* (ub-lb) + lb.
        positions = rng.uniform(lower, upper, size=(count, dimension))
        best_position: np.ndarray | None = None
        best_fitness = float("inf")
        max_iterations = max(1, int(np.ceil(max_evals / count)))
        trace: list[dict[str, Any]] = []
        progress_interval = max(1, max_evals // 100)
        started = perf_counter()
        iteration = 0

        while evaluator.remaining > 0 and iteration < max_iterations:
            temperature = 1.0 - iteration / max_iterations
            distances = np.zeros_like(positions)

            # The reference code evaluates/clips the current population first,
            # then updates all coordinates; the updated final population is not
            # evaluated until a subsequent iteration (which matches its NFE loop).
            evaluated_this_generation = 0
            for i in range(count):
                if evaluator.remaining <= 0:
                    break
                positions[i] = np.clip(positions[i], lower, upper)
                fitness = evaluator.evaluate(positions[i])
                evaluated_this_generation += 1
                if fitness < best_fitness:
                    best_fitness = float(fitness)
                    best_position = positions[i].copy()
                if best_position is not None:
                    distances[i] = np.abs(best_position - positions[i])

            if best_position is None:
                raise RuntimeError("PySOA failed to evaluate an initial candidate")

            point = {
                "nfe": evaluator.nfe,
                "best_so_far": float(best_fitness),
                "population_diversity": normalized_population_diversity(positions, lower, upper),
                "iteration": iteration + 1,
            }
            trace.append(point)
            if progress_callback and (
                evaluator.nfe % progress_interval == 0
                or evaluator.remaining == 0
            ):
                progress_callback({**point, "max_evals": max_evals})

            # MATLAB performs the position update after the generation's
            # evaluations. On the final generation it has no effect on the
            # returned best-so-far result, so avoid unnecessary unscored work.
            if evaluator.remaining <= 0:
                break

            for i in range(count):
                humidity = float(rng.random())
                transparency = float(rng.random())
                lighting = float(rng.random())
                air_pollution = float(rng.random())

                for j in range(dimension):
                    hidden = int(rng.integers(0, 2))
                    distance = float(distances[i, j])
                    pheromone = temperature / (distance + exp(humidity + air_pollution))

                    if distance <= self.max_distance:
                        # Keep the published MATLAB expression; it is not
                        # clipped to [0,1] in the reference implementation.
                        cosine = cos(distance)
                        sight = transparency * (lighting / cosine)
                    else:
                        sight = 0.0

                    infrared = self._infrared_radiation(lighting, temperature)
                    movement_scale = pheromone * log10(infrared) * sight

                    if hidden == 0:
                        if abs(pheromone) < 0.5:
                            step = float(rng.random())
                            if step < 0.5:
                                positions[i, j] = best_position[j] + step * positions[i, j]
                            else:
                                positions[i, j] = best_position[j] - step * positions[i, j]
                        else:
                            positions[i, j] = (
                                best_position[j] - movement_scale * positions[i, j]
                            )
                    else:
                        random_index = int(rng.integers(0, count))
                        positions[i, j] = (
                            best_position[j] - movement_scale * positions[random_index, j]
                        )

            iteration += 1

        assert best_position is not None
        return OptimizationResult(
            best_position=best_position,
            best_fitness=best_fitness,
            nfe=evaluator.nfe,
            runtime_seconds=perf_counter() - started,
            convergence=trace,
            seed=seed,
            algorithm=self.name,
            problem=problem.name,
            metadata={
                "reference_paper": "Diab et al., Cluster Computing 29, 274 (2026)",
                "doi": "10.1007/s10586-026-05958-5",
                "reference_matlab_repository": (
                    "https://github.com/Mahmoud-Sci/"
                    "PySOA--A-Novel-Bio-Inspired-Python-Snake-Optimization-Algorithm"
                ),
                "reference_implementation": "MATLAB-source-faithful algorithmic port",
                "rng_note": "NumPy seeded generator; not bit-for-bit MATLAB RNG compatible.",
                "initialization": "uniform_random (as in initialization.m)",
                "population_size": count,
                "max_distance": self.max_distance,
                "max_iterations_budget_derived": max_iterations,
                "nfe_accounting": "exact ObjectiveEvaluator budget",
                "replication_caveat": (
                    "The MATLAB source uses 32 μm in Infrared_Radiation.m, while "
                    "the paper's remark mentions 30 μm; source code uses "
                    "J=Temp*lighting and does not clip sight to [0,1]. This is "
                    "the source-faithful variant, not an equation-corrected variant. "
                    "The MATLAB code uses coordinate-wise absolute distance rather "
                    "than an L2 norm. The NumPy RNG stream differs from MATLAB's."
                ),
            },
        )
