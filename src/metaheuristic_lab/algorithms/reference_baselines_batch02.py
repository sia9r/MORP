# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
"""Second batch of paper-derived reference algorithms.

These are independent Python implementations derived from the cited papers and
public author materials. They enforce MORP's exact NFE budget. They are NOT
claimed to be bitwise-equivalent MATLAB ports until parity tests are completed.
"""
from __future__ import annotations

from math import gamma, pi, sin, cos, exp
from time import perf_counter
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm, ProgressCallback
from metaheuristic_lab.core.diversity import normalized_population_diversity
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


def _clip(x: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    return np.clip(np.asarray(x, dtype=float), lo, hi)


def _levy(rng: np.random.Generator, shape: tuple[int, ...], beta: float = 1.5) -> np.ndarray:
    """Mantegna Lévy-flight step used by the source algorithms."""
    sigma = (
        gamma(1 + beta) * sin(pi * beta / 2)
        / (gamma((1 + beta) / 2) * beta * 2 ** ((beta - 1) / 2))
    ) ** (1 / beta)
    u = rng.normal(0.0, sigma, size=shape)
    v = rng.normal(0.0, 1.0, size=shape)
    return u / np.maximum(np.abs(v), 1e-12) ** (1 / beta)


def _trace(nfe: int, best: float, x: np.ndarray, lo: np.ndarray, hi: np.ndarray):
    return {
        "nfe": int(nfe),
        "best_so_far": float(best),
        "population_diversity": float(normalized_population_diversity(x, lo, hi)),
    }


def _result(name: str, problem: ContinuousProblem, seed: int,
            evaluator: ObjectiveEvaluator, best_x: np.ndarray, best_f: float,
            started: float, trace: list[dict[str, Any]], metadata: dict[str, Any]):
    return OptimizationResult(
        best_x, best_f, evaluator.nfe, perf_counter() - started, trace,
        seed, name, problem.name, metadata=metadata,
    )


class HippopotamusOptimization(OptimizationAlgorithm):
    """HO translated from the public author MATLAB HO.m, with exact NFE control."""

    name = "HO"
    family = "swarm"
    description = "Original three-phase Hippopotamus Optimization: herd exploration, predator defense, and local escape."
    minimum_population_size = 4

    def __init__(self, population_size: int = 30, levy_beta: float = 1.5,
                 temperature_schedule: str = "exponential") -> None:
        if population_size < 4:
            raise ValueError("HO requires population_size >= 4")
        if levy_beta <= 0 or levy_beta >= 2:
            raise ValueError("levy_beta must be in (0, 2)")
        if temperature_schedule not in {"exponential", "linear"}:
            raise ValueError("temperature_schedule must be 'exponential' or 'linear'")
        self.population_size = int(population_size)
        self.levy_beta = float(levy_beta)
        self.temperature_schedule = temperature_schedule

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < self.population_size:
            raise ValueError("max_evals must cover the initial population")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = self.population_size
        half = n // 2
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        fit = np.full(n, np.inf)
        best_x = x[0].copy()
        best_f = float("inf")
        trace: list[dict[str, Any]] = []
        started = perf_counter()
        interval = max(1, max_evals // 100)

        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_f, best_x = float(fit[i]), x[i].copy()

        iteration = 1
        # The author MATLAB implementation evaluates approximately 3N candidates
        # per complete iteration after initialization (two half-population phases
        # plus the all-population escape phase). The loop is stopped by NFE.
        max_iter = max(1, int(np.ceil(max(0, max_evals - evaluator.nfe) / (3 * n))) + 1)

        while evaluator.remaining:
            dominant = best_x.copy()
            # Phase 1: first half of the herd; two candidate evaluations/member.
            for i in range(half):
                if not evaluator.remaining:
                    break
                i1, i2 = int(rng.integers(1, 3)), int(rng.integers(1, 3))
                group_count = int(rng.integers(1, n + 1))
                group_idx = rng.choice(n, size=group_count, replace=False)
                mean_group = np.mean(x[group_idx], axis=0)
                ip1 = rng.integers(0, 2, size=2)
                alfa = [
                    i2 * rng.random(problem.dimension) + (1 - ip1[0]),
                    2 * rng.random(problem.dimension) - 1,
                    rng.random(problem.dimension),
                    i1 * rng.random(problem.dimension) + (1 - ip1[1]),
                    float(rng.random()),
                ]
                a = alfa[int(rng.integers(0, 5))]
                b = alfa[int(rng.integers(0, 5))]
                p1 = _clip(x[i] + rng.random() * (dominant - i1 * x[i]), lo, hi)
                if self.temperature_schedule == "linear":
                    temp = max(0.0, 1.0 - iteration / max_iter)
                else:
                    temp = float(np.exp(-iteration / max_iter))
                if temp > 0.6:
                    p2 = x[i] + a * (dominant - i2 * mean_group)
                elif rng.random() > 0.5:
                    p2 = x[i] + b * (mean_group - dominant)
                else:
                    p2 = rng.uniform(lo, hi)
                p2 = _clip(p2, lo, hi)

                val = evaluator.evaluate(p1)
                if val < fit[i]:
                    x[i], fit[i] = p1, val
                if val < best_f:
                    best_f, best_x = float(val), p1.copy()
                if not evaluator.remaining:
                    break
                val = evaluator.evaluate(p2)
                if val < fit[i]:
                    x[i], fit[i] = p2, val
                if val < best_f:
                    best_f, best_x = float(val), p2.copy()

            # Phase 2: remaining herd members, predator defense; predator and
            # candidate each consume one objective evaluation. Odd populations
            # are supported by assigning the extra member to this phase.
            levy = 0.05 * _levy(rng, (n, problem.dimension), self.levy_beta)
            for i in range(half, n):
                if not evaluator.remaining:
                    break
                predator = rng.uniform(lo, hi)
                predator_fit = evaluator.evaluate(predator)
                distance = np.abs(predator - x[i])
                b = rng.uniform(2.0, 4.0)
                c = rng.uniform(1.0, 1.5)
                d = rng.uniform(2.0, 3.0)
                angle = rng.uniform(-2 * pi, 2 * pi)
                scale = b / (c - d * np.cos(angle))
                if fit[i] > predator_fit:
                    p3 = levy[i] * predator + scale / np.maximum(distance, 1e-12)
                else:
                    p3 = levy[i] * predator + scale / (
                        2.0 * distance + rng.random(problem.dimension) + 1e-12
                    )
                p3 = _clip(p3, lo, hi)
                if not evaluator.remaining:
                    break
                val = evaluator.evaluate(p3)
                if val < fit[i]:
                    x[i], fit[i] = p3, val
                if val < best_f:
                    best_f, best_x = float(val), p3.copy()

            # Phase 3: escape from predator; one local candidate/member.
            for i in range(n):
                if not evaluator.remaining:
                    break
                lo_local, hi_local = lo / iteration, hi / iteration
                choices = [
                    2.0 * rng.random(problem.dimension) - 1.0,
                    float(rng.random()),
                    float(rng.normal()),
                ]
                dvec = choices[int(rng.integers(0, 3))]
                p4 = x[i] + rng.random() * (
                    lo_local + dvec * (hi_local - lo_local)
                )
                p4 = _clip(p4, lo, hi)
                val = evaluator.evaluate(p4)
                if val < fit[i]:
                    x[i], fit[i] = p4, val
                if val < best_f:
                    best_f, best_x = float(val), p4.copy()

                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, best_f, x, lo, hi))
        return _result(self.name, problem, seed, evaluator, best_x, best_f, started, trace, {
            "population_size": n,
            "temperature_schedule": self.temperature_schedule,
            "variant": "HO three-phase equations with configurable temperature schedule and exact-NFE loop",
            "source": "https://github.com/inimakhan/HO",
            "paper": "Amiri et al. (2024), Scientific Reports 14:5032, DOI 10.1038/s41598-024-54910-3",
            "validation_status": "author MATLAB source reviewed; stochastic MATLAB parity not yet run",
            "parameter_note": "PySOA Table 4 describes Tp as linearly decreasing. Select temperature_schedule='linear' for the PySOA comparator protocol; the author MATLAB/original HO schedule is exponential and remains available as the default.",
            "nfe_policy": "exact budget; partial phase/iteration may occur at budget boundary",
        })


class MantisSearchAlgorithm(OptimizationAlgorithm):
    """Original Mantis Search Algorithm (MSA), not Moth Search or Mantis Shrimp."""

    name = "MSA"
    family = "swarm"
    description = "Original Mantis Search Algorithm with pursuer/ambush search, attack, and sexual-cannibalism operators."
    minimum_population_size = 4

    def __init__(self, population_size: int = 30, archive_length: float = 1.0,
                 strike_failure: float = 0.5, gravity_rate: float = 6.0,
                 exploration_probability: float = 0.5,
                 sexual_cannibalism_probability: float = 0.2,
                 recycling_schedule: str = "cyclic") -> None:
        if population_size < 4:
            raise ValueError("MSA requires population_size >= 4")
        if archive_length != 1.0:
            raise ValueError("The PySOA paper comparator uses archive_length A=1.0")
        if not 0 <= strike_failure <= 1 or gravity_rate <= 0:
            raise ValueError("invalid MSA strike parameters")
        if not 0 <= exploration_probability <= 1 or not 0 <= sexual_cannibalism_probability <= 1:
            raise ValueError("MSA probabilities must be in [0, 1]")
        if recycling_schedule not in {"cyclic", "linear"}:
            raise ValueError("recycling_schedule must be 'cyclic' or 'linear'")
        self.population_size = int(population_size)
        self.archive_length = float(archive_length)
        self.strike_failure = float(strike_failure)
        self.gravity_rate = float(gravity_rate)
        self.exploration_probability = float(exploration_probability)
        self.sexual_cannibalism_probability = float(sexual_cannibalism_probability)
        self.recycling_schedule = recycling_schedule

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < self.population_size:
            raise ValueError("max_evals must cover the initial population")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n, dim = self.population_size, problem.dimension
        x = rng.uniform(lo, hi, size=(n, dim))
        fit = np.full(n, np.inf)
        best_x = x[0].copy()
        best_f = float("inf")
        archive_x = x[0].copy()
        archive_f = float("inf")
        trace: list[dict[str, Any]] = []
        started = perf_counter()
        interval = max(1, max_evals // 100)
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_f, best_x = float(fit[i]), x[i].copy()
            if fit[i] < archive_f:
                archive_f, archive_x = float(fit[i]), x[i].copy()

        iteration = 1
        # Approximate iteration horizon is used only for the published schedules;
        # the stopping condition remains the exact objective-evaluation budget.
        horizon = max(1, int(np.ceil(max(0, max_evals - evaluator.nfe) / (1.5 * n))) + 1)
        while evaluator.remaining:
            if rng.random() < self.exploration_probability:
                cycle = (iteration % max(1.0, horizon / 2.0)) / max(1.0, horizon / 2.0)
                mu = max(0.0, 1.0 - iteration / horizon)
                f_explore = (
                    min(1.0, iteration / horizon)
                    if self.recycling_schedule == "linear" else cycle
                )
                for i in range(n):
                    if not evaluator.remaining:
                        break
                    others = np.delete(np.arange(n), i)
                    a, b, c = rng.choice(others, size=3, replace=False)
                    if rng.random() < f_explore:
                        tau1 = _levy(rng, (dim,), 1.5)
                        tau2 = abs(float(rng.normal()))
                        r1, r2 = rng.random(), rng.random()
                        if r1 <= r2:
                            candidate = (
                                x[i] + tau1 * (x[i] - x[a])
                                + tau2 * (x[a] - x[b])
                            )
                        else:
                            r3 = rng.random(dim)
                            r4, r5 = rng.random(dim), rng.random(dim)
                            u = (r4 >= r5).astype(float)
                            candidate = x[i] * u + (x[a] + r3 * (x[b] - x[c])) * (1.0 - u)
                    else:
                        # Ambush: the original MSA uses a length-one external archive.
                        ar = archive_x.copy()
                        alpha = np.cos(pi * rng.random()) * mu
                        aidx = int(rng.choice(others))
                        if rng.random() <= rng.random():
                            candidate = x[i] + alpha * (ar - x[aidx])
                        else:
                            r6 = rng.random()
                            r7 = rng.random(dim)
                            candidate = ar + (2.0 * r6 - 1.0) * mu * (
                                lo + r7 * (hi - lo)
                            )
                    candidate = _clip(candidate, lo, hi)
                    value = evaluator.evaluate(candidate)
                    if value < fit[i]:
                        x[i], fit[i] = candidate, value
                        if value < archive_f:
                            archive_x, archive_f = candidate.copy(), float(value)
                    if value < best_f:
                        best_x, best_f = candidate.copy(), float(value)

            else:
                pf = self.strike_failure * max(0.0, 1.0 - iteration / horizon)
                mu = max(0.0, 1.0 - iteration / horizon)
                for i in range(n):
                    if not evaluator.remaining:
                        break
                    others = np.delete(np.arange(n), i)
                    a, b = rng.choice(others, size=2, replace=False)
                    r11 = rng.random(dim)
                    r13, r14 = rng.random(), rng.random()
                    if r13 < r14:
                        candidate = x[i] + r11 * (x[a] - x[b])
                    elif r14 < r13 and r14 < pf:
                        l = rng.uniform(-2.0, 1.0)
                        vs = 1.0 / (1.0 + np.exp(np.clip(l * self.gravity_rate, -60, 60)))
                        ds = best_x - x[i]
                        candidate = (x[i] + best_x) / 2.0 + vs * ds
                    else:
                        l = rng.uniform(-2.0, 1.0)
                        r12 = rng.random()
                        candidate = (
                            x[i] + np.exp(np.clip(2.0 * l, -60, 60))
                            * np.cos(2.0 * pi * l) * np.abs(x[i] - archive_x)
                            + (2.0 * r12 - 1.0) * (hi - lo)
                        )
                    candidate = _clip(candidate, lo, hi)
                    value = evaluator.evaluate(candidate)
                    if value < fit[i]:
                        x[i], fit[i] = candidate, value
                        if value < archive_f:
                            archive_x, archive_f = candidate.copy(), float(value)
                    if value < best_f:
                        best_x, best_f = candidate.copy(), float(value)

            # Sexual cannibalism, triggered at the paper's Pc probability.
            if evaluator.remaining and rng.random() < self.sexual_cannibalism_probability:
                mu = max(0.0, 1.0 - iteration / horizon)
                x11 = x[0].copy()
                for i in range(n):
                    if not evaluator.remaining:
                        break
                    others = np.delete(np.arange(n), i)
                    a = int(rng.choice(others))
                    u = (rng.random(dim) >= rng.random(dim)).astype(float)
                    r15, r16 = rng.random(dim), rng.random(dim)
                    r17, r18 = rng.random(), rng.random()
                    pt = rng.random() * mu
                    if r17 < r18:
                        candidate = x[i] * u + (
                            x11 + r15 * (x[i] - x11)
                        ) * (1.0 - u)
                    elif r18 < r17 and r18 < pt:
                        candidate = x[i] + r16 * (x[i] - x[a])
                    else:
                        l = rng.uniform(-2.0, 1.0)
                        candidate = x[a] * np.cos(2.0 * pi * l) * mu
                    candidate = _clip(candidate, lo, hi)
                    value = evaluator.evaluate(candidate)
                    if value < fit[i]:
                        x[i], fit[i] = candidate, value
                        if value < archive_f:
                            archive_x, archive_f = candidate.copy(), float(value)
                    if value < best_f:
                        best_x, best_f = candidate.copy(), float(value)

            if evaluator.nfe % interval == 0 or not evaluator.remaining:
                point = _trace(evaluator.nfe, best_f, x, lo, hi)
                trace.append(point)
                if progress_callback:
                    progress_callback({**point, "max_evals": max_evals})
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, best_f, x, lo, hi))
        return _result(self.name, problem, seed, evaluator, best_x, best_f, started, trace, {
            "population_size": n, "archive_length": self.archive_length,
            "strike_failure_initial": self.strike_failure, "gravity_rate": self.gravity_rate,
            "exploration_probability": self.exploration_probability,
            "sexual_cannibalism_probability": self.sexual_cannibalism_probability,
            "recycling_schedule": self.recycling_schedule,
            "variant": "MSA paper-derived implementation with selectable recycling-factor schedule",
            "source": "https://github.com/redamohamed8/Mantis-Search-Algorithm-MSA-",
            "paper": "Abdel-Basset et al. (2023), DOI 10.1016/j.cma.2023.116200",
            "validation_status": "equations transcribed from original-paper description; MATLAB parity pending",
            "known_note": "The original paper's attack/ambush notation contains vector/scalar ambiguities. Select recycling_schedule='linear' for the PySOA Table 4 F schedule (0 to 1); the original cyclic schedule remains available as the default.",
        })


class PelicanOptimizationAlgorithm(OptimizationAlgorithm):
    """Original POA equations with PySOA Table 4's decaying exploitation coefficient."""

    name = "POA"
    family = "swarm"
    description = "Pelican Optimization Algorithm with prey approach exploration and water-surface exploitation."
    minimum_population_size = 2

    def __init__(self, population_size: int = 30, exploitation_start: float = 0.2,
                 exploitation_end: float = 0.0) -> None:
        if population_size < 2:
            raise ValueError("POA requires population_size >= 2")
        if exploitation_start < 0 or exploitation_end < 0:
            raise ValueError("POA exploitation coefficients must be non-negative")
        self.population_size = int(population_size)
        self.exploitation_start = float(exploitation_start)
        self.exploitation_end = float(exploitation_end)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < 2:
            raise ValueError("max_evals must be >= 2")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(self.population_size, max_evals)
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        fit = np.full(n, np.inf)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, Any]] = []
        started = perf_counter()
        interval = max(1, max_evals // 100)
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_x, best_f = x[i].copy(), float(fit[i])

        iteration = 1
        horizon = max(1, int(np.ceil(max(0, max_evals - evaluator.nfe) / (2 * n + 1))) + 1)
        while evaluator.remaining:
            prey = rng.uniform(lo, hi)
            prey_f = evaluator.evaluate(prey)
            for i in range(n):
                if not evaluator.remaining:
                    break
                integer_i = int(rng.integers(1, 3))
                r = rng.random(problem.dimension)
                if prey_f < fit[i]:
                    p1 = x[i] + r * (prey - integer_i * x[i])
                else:
                    p1 = x[i] + r * (x[i] - prey)
                p1 = _clip(p1, lo, hi)
                value = evaluator.evaluate(p1)
                if value < fit[i]:
                    x[i], fit[i] = p1, value
                if value < best_f:
                    best_x, best_f = p1.copy(), float(value)
                if not evaluator.remaining:
                    break
                frac = min(1.0, iteration / horizon)
                coeff = self.exploitation_start + frac * (
                    self.exploitation_end - self.exploitation_start
                )
                p2 = x[i] + coeff * (2.0 * rng.random(problem.dimension) - 1.0) * x[i]
                p2 = _clip(p2, lo, hi)
                value = evaluator.evaluate(p2)
                if value < fit[i]:
                    x[i], fit[i] = p2, value
                if value < best_f:
                    best_x, best_f = p2.copy(), float(value)
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, best_f, x, lo, hi))
        return _result(self.name, problem, seed, evaluator, best_x, best_f, started, trace, {
            "population_size": n, "exploration_I": "uniform integer in {1,2}",
            "exploitation_coefficient": [self.exploitation_start, self.exploitation_end],
            "variant": "original POA phases; exploitation coefficient follows PySOA Table 4 schedule",
            "source": "https://www.mdpi.com/1424-8220/22/3/855",
            "validation_status": "paper-equation implementation; MATLAB parity pending",
            "parameter_note": "Original POA paper uses constant R=0.2; PySOA Table 4 specifies a 0.2-to-0 schedule. This implementation follows the PySOA comparator table. The exploration integer I is sampled uniformly from {1,2}.",
        })


class GyroFireworksAlgorithm(OptimizationAlgorithm):
    """Gyro Fireworks Algorithm (GFA) derived from the 2024 AIP Advances paper."""

    name = "GFA"
    family = "physics"
    description = "Four-stage Gyro Fireworks Algorithm: expanding spiral, collision pop-off, aggregation, and shrinking spiral."
    minimum_population_size = 3

    def __init__(self, population_size: int = 30, sparks_per_firework: int = 50,
                 levy_beta: float = 1.5, spiral_alpha: float = 10.0,
                 radius_tau: float = 100.0) -> None:
        if population_size < 3 or sparks_per_firework < 1:
            raise ValueError("GFA requires population_size >= 3 and positive sparks_per_firework")
        self.population_size = int(population_size)
        self.sparks_per_firework = int(sparks_per_firework)
        self.levy_beta = float(levy_beta)
        self.spiral_alpha = float(spiral_alpha)
        self.radius_tau = float(radius_tau)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < self.population_size:
            raise ValueError("max_evals must cover the initial population")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n, dim = self.population_size, problem.dimension
        x = rng.uniform(lo, hi, size=(n, dim))
        fit = np.full(n, np.inf)
        pbest = x.copy()
        pbest_fit = np.full(n, np.inf)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, Any]] = []
        started = perf_counter()
        interval = max(1, max_evals // 100)
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            pbest_fit[i] = fit[i]
            pbest[i] = x[i].copy()
            if fit[i] < best_f:
                best_x, best_f = x[i].copy(), float(fit[i])

        iteration = 1
        horizon = max(1, int(np.ceil(max(0, max_evals - evaluator.nfe) / n)) + 1)
        theta_max = 10.0 * pi
        while evaluator.remaining:
            frac = min(1.0, iteration / horizon)
            for i in range(n):
                if not evaluator.remaining:
                    break
                current = x[i].copy()
                if frac <= 0.01:
                    # Expanded spiral: Lévy displacement plus helical spark.
                    levy = 0.05 * 0.5 * _levy(rng, (dim,), self.levy_beta)
                    rmax = (hi - lo) / self.radius_tau
                    spark_index = (i % max(1, self.sparks_per_firework)) + 1
                    radius = (spark_index / self.sparks_per_firework) * rmax
                    theta = (spark_index / self.sparks_per_firework) * theta_max
                    noise = rng.normal(0.0, np.maximum(rmax * self.spiral_alpha, 1e-12))
                    candidate = current + levy
                    for d in range(dim):
                        candidate[d] += radius[d] * (
                            np.cos(theta) if d % 2 == 0 else np.sin(theta)
                        ) + noise[d]
                elif frac <= 0.50:
                    # Collision pop-off or early collision aggregation.
                    if rng.random() < 0.8:
                        k = int(rng.choice(np.delete(np.arange(n), i)))
                        rvec = rng.random(dim)
                        if fit[k] < fit[i]:
                            candidate = pbest[i] + rvec * (x[k] - 1.1 * rng.random() * current)
                        else:
                            candidate = pbest[i] + rvec * (current - x[k])
                    else:
                        candidate = current + rng.random(dim) * (best_x - current)
                elif frac <= 0.99:
                    # Later aggregation: three directional alternatives around gbest.
                    m = int(rng.choice(np.delete(np.arange(n), i)))
                    p1, p2 = 0.3, 0.6
                    w1, w2, w3 = 1.5 * rng.random(), 1.0 + 1.5 * rng.random(), rng.random() / 100.0
                    dv = np.where(rng.random(dim) < 0.2, rng.random(dim), 0.0)
                    r = rng.random()
                    if r < p1:
                        candidate = best_x + w1 * (pbest[i] - w2 * x[m])
                    elif r < p2:
                        candidate = best_x + w1 * dv * (pbest[i] - x[m])
                    else:
                        candidate = best_x + w3 * (pbest[i] - w2 * x[m])
                else:
                    # Contracting spiral around each firework's historical best.
                    rmax = (hi - lo) / max(iteration * 100.0, 1.0)
                    spark_index = (i % max(1, self.sparks_per_firework)) + 1
                    radius = (spark_index / self.sparks_per_firework) * rmax
                    theta = (spark_index / self.sparks_per_firework) * theta_max
                    noise = rng.normal(0.0, np.maximum(rmax * 10.0, 1e-12))
                    candidate = pbest[i].copy()
                    for d in range(dim):
                        candidate[d] += radius[d] * (
                            np.cos(theta) if d % 2 == 0 else np.sin(theta)
                        ) + noise[d]

                candidate = _clip(candidate, lo, hi)
                value = evaluator.evaluate(candidate)
                x[i], fit[i] = candidate, value
                if value < pbest_fit[i]:
                    pbest[i], pbest_fit[i] = candidate.copy(), float(value)
                if value < best_f:
                    best_x, best_f = candidate.copy(), float(value)
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, best_f, x, lo, hi))
        return _result(self.name, problem, seed, evaluator, best_x, best_f, started, trace, {
            "population_size": n, "sparks_per_firework": self.sparks_per_firework,
            "levy_beta": self.levy_beta, "spiral_alpha": self.spiral_alpha,
            "radius_tau": self.radius_tau,
            "variant": "paper-derived GFA 4-stage framework; exact-NFE adaptation",
            "source": "https://doi.org/10.1063/5.0213886",
            "validation_status": "equations and stage schedule transcribed from paper; MATLAB parity pending",
            "parameter_note": "PySOA Table 4 lists m=50, Smin=5, Smax=50, Amax(bound-dependent), Amin=e^-4. These are not the parameters used by the cited 2024 GFA paper, which specifies α=10, β=1.5, u=0.5, τ=100. This class follows the cited GFA paper; exact reproduction of the PySOA comparator requires resolving this source mismatch.",
        })


class KirchhoffsLawAlgorithm(OptimizationAlgorithm):
    """KLA paper-derived implementation with three-branch KCL-style updates."""

    name = "KLA"
    family = "physics"
    description = "Kirchhoff's Law Algorithm using objective-dependent branch resistance and current-flow population updates."
    minimum_population_size = 4

    def __init__(self, population_size: int = 30) -> None:
        if population_size < 4:
            raise ValueError("KLA requires population_size >= 4")
        self.population_size = int(population_size)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < self.population_size:
            raise ValueError("max_evals must cover the initial population")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n, dim = self.population_size, problem.dimension
        x = rng.uniform(lo, hi, size=(n, dim))
        fit = np.full(n, np.inf)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, Any]] = []
        started = perf_counter()
        interval = max(1, max_evals // 100)
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_x, best_f = x[i].copy(), float(fit[i])

        iteration = 1
        while evaluator.remaining:
            # Snapshot ensures synchronous KCL updates from the previous network state.
            old_x, old_fit = x.copy(), fit.copy()
            for i in range(n):
                if not evaluator.remaining:
                    break
                candidates = np.delete(np.arange(n), i)
                branches = rng.choice(candidates, size=3, replace=False)
                # The paper defines objective-dependent resistances. A positive
                # shifted cost is used so the ratio remains stable on shifted CEC
                # functions that can have negative objective values.
                shifted = old_fit - np.min(old_fit[np.isfinite(old_fit)]) + 1e-12
                fi = max(float(shifted[i]), 1e-12)
                currents = np.zeros((3, dim), dtype=float)
                for q, j in enumerate(branches):
                    fj = max(float(shifted[j]), 1e-12)
                    r1, r2, r3 = rng.random(), rng.random(), rng.random()
                    resistance = 1.0 / max(
                        (r1 + r2) * (fi / fj) ** 2 * r3, 1e-12
                    )
                    # Current direction is from higher-cost node toward lower-cost node.
                    direction = 1.0 if old_fit[j] < old_fit[i] else (
                        -1.0 if old_fit[j] > old_fit[i] else 0.0
                    )
                    currents[q] = direction * (old_x[j] - old_x[i]) / resistance
                delta = np.sum(currents, axis=0) / 3.0
                candidate = _clip(old_x[i] + delta, lo, hi)
                value = evaluator.evaluate(candidate)
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                if value < best_f:
                    best_x, best_f = candidate.copy(), float(value)
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace(evaluator.nfe, best_f, x, lo, hi))
        return _result(self.name, problem, seed, evaluator, best_x, best_f, started, trace, {
            "population_size": n,
            "variant": "paper-derived KLA; synchronous three-branch current update",
            "source": "https://doi.org/10.1007/s10462-025-11289-5",
            "validation_status": "KCL model and paper equations reviewed; author MATLAB parity pending",
            "known_note": "The published OCR text obscures parts of Eq. (5)-(7); resistance/current transcription is an explicit implementation interpretation and must be checked against author KLA.m before scientific certification.",
        })
