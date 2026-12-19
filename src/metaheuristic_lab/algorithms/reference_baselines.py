# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-REFBASELINES-20261211
"""Paper-derived reference candidates for the PySOA comparison set.

These implementations enforce MORP's exact objective-evaluation budget. Their
scientific provenance/validation status is recorded in result metadata and the
reference-baseline research notes. They are not claimed to be bitwise MATLAB
ports unless explicitly stated in those notes.
"""
from __future__ import annotations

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


def _safe_exp_ratio(numerator: float, denominator: float) -> float:
    # The published formula is exp(-f_a/f_b). Clipping prevents numerical
    # overflow for shifted/negative benchmark functions without changing the
    # intended behavior in its normal positive-fitness domain.
    den = denominator if abs(denominator) > 1e-14 else (1e-14 if denominator >= 0 else -1e-14)
    return float(np.exp(np.clip(-numerator / den, -60.0, 60.0)))


def _trace_point(nfe: int, best: float, positions: np.ndarray,
                 lo: np.ndarray, hi: np.ndarray) -> dict[str, float | int | None]:
    return {
        "nfe": int(nfe),
        "best_so_far": float(best),
        "population_diversity": float(normalized_population_diversity(positions, lo, hi)),
    }


def _finish(name: str, problem: ContinuousProblem, seed: int, evaluator: ObjectiveEvaluator,
            best_x: np.ndarray, best_f: float, start: float,
            trace: list[dict[str, float | int | None]], metadata: dict[str, Any]) -> OptimizationResult:
    return OptimizationResult(
        best_x, best_f, evaluator.nfe, perf_counter() - start, trace,
        seed, name, problem.name, metadata=metadata,
    )


class HolisticSwarmOptimization(OptimizationAlgorithm):
    """HSO author-code port (RMS displacement, SA acceptance, adaptive mutation)."""

    name = "HSO"
    family = "swarm"
    description = "Holistic Swarm Optimization using whole-population RMS displacement, simulated-annealing acceptance and adaptive mutation."
    minimum_population_size = 2

    def __init__(self, population_size: int = 30, alpha: float = 3.0,
                 initial_temperature: float = 10000.0, cooling_rate: float = 0.995,
                 initial_mutation_rate: float = 0.5, final_mutation_rate: float = 0.1,
                 initial_mutation_step: float = 0.3, final_mutation_step: float = 0.1) -> None:
        if population_size < 2:
            raise ValueError("HSO requires population_size >= 2")
        if initial_temperature <= 0 or not 0 < cooling_rate <= 1:
            raise ValueError("HSO temperature must be positive and cooling_rate in (0, 1]")
        self.population_size = int(population_size)
        self.alpha = float(alpha)
        self.initial_temperature = float(initial_temperature)
        self.cooling_rate = float(cooling_rate)
        self.initial_mutation_rate = float(initial_mutation_rate)
        self.final_mutation_rate = float(final_mutation_rate)
        self.initial_mutation_step = float(initial_mutation_step)
        self.final_mutation_step = float(final_mutation_step)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < 2:
            raise ValueError("HSO requires max_evals >= 2")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(self.population_size, max_evals)
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        x_new = x.copy()
        fit = np.full(n, np.inf)
        best_x = x[0].copy()
        best_f = float("inf")
        trace: list[dict[str, float | int | None]] = []
        max_iter = max(1, int(np.ceil(max_evals / n)))
        interval = max(1, max_evals // 100)
        start = perf_counter()
        iteration = 0

        while evaluator.remaining:
            temp = self.initial_temperature * (self.cooling_rate ** iteration)
            frac = min(1.0, iteration / max_iter)
            mut_rate = self.initial_mutation_rate + frac * (self.final_mutation_rate - self.initial_mutation_rate)
            mut_step = self.initial_mutation_step + frac * (self.final_mutation_step - self.initial_mutation_step)

            for i in range(n):
                if not evaluator.remaining:
                    break
                candidate = _clip(x_new[i], lo, hi)
                value = evaluator.evaluate(candidate)
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                elif np.isfinite(fit[i]) and temp > 0:
                    delta = value - fit[i]
                    if rng.random() < np.exp(np.clip(-delta / temp, -700.0, 0.0)):
                        x[i], fit[i] = candidate, value
                if value < best_f:
                    best_f, best_x = float(value), candidate.copy()
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace_point(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

            if not evaluator.remaining:
                break
            order = np.argsort(fit)
            x, fit = x[order], fit[order]
            if fit[0] < best_f:
                best_f, best_x = float(fit[0]), x[0].copy()

            rms = float(np.sqrt(np.mean(np.square(fit))))
            differences = rms - fit
            denom = float(np.sum(np.abs(differences)))
            coefficients = differences / denom if denom > 1e-14 else np.zeros_like(differences)
            for i in range(n):
                # MATLAB HSO draws a fresh N-vector of random weights for
                # every coordinate (not one shared weight vector per agent).
                for j in range(problem.dimension):
                    weights = rng.random(n)
                    displacement = self.alpha * np.sum(
                        weights * coefficients * (x[:, j] - x[i, j])
                    )
                    x_new[i, j] = x[i, j] + displacement
                if rng.random() < mut_rate:
                    x_new[i] += mut_step * rng.standard_normal(problem.dimension)
                x_new[i] = _clip(x_new[i], lo, hi)
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace_point(evaluator.nfe, best_f, x, lo, hi))
        return _finish(self.name, problem, seed, evaluator, best_x, best_f, start, trace, {
            "population_size": n, "variant": "author MATLAB HSO.m port with MORP NFE control",
            "source": "https://github.com/ebrahimakbary/HSO",
            "validation_status": "source-reviewed; MATLAB parity not yet run",
        })


class BirdsOfPreyBasedOptimization(OptimizationAlgorithm):
    """BPBO paper-derived implementation using the four published hunting moves."""

    name = "BPBO"
    family = "swarm"
    description = "Birds of Prey-Based Optimization with individual, group, competition and relocation moves."
    minimum_population_size = 3

    def __init__(self, population_size: int = 30, finding_probability: float = 0.7) -> None:
        if population_size < 3:
            raise ValueError("BPBO requires population_size >= 3")
        if not 0 <= finding_probability <= 1:
            raise ValueError("finding_probability must be in [0, 1]")
        self.population_size = int(population_size)
        self.finding_probability = float(finding_probability)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < 3:
            raise ValueError("BPBO requires max_evals >= 3")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(self.population_size, max_evals)
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        fit = np.full(n, np.inf)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, float | int | None]] = []
        interval = max(1, max_evals // 100)
        start = perf_counter()
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_f, best_x = float(fit[i]), x[i].copy()

        if evaluator.nfe:
            trace.append(_trace_point(evaluator.nfe, best_f, x, lo, hi))

        while evaluator.remaining:
            order = np.argsort(fit)
            x, fit = x[order], fit[order]
            prey, worst, mean = x[0].copy(), x[-1].copy(), np.mean(x, axis=0)
            for i in range(n):
                if not evaluator.remaining:
                    break
                if rng.random() < self.finding_probability:
                    phase = int(rng.integers(0, 3))
                    if phase == 0:  # Individual hunting, Eq. (2)
                        k = int(rng.integers(1, 3))
                        candidate = x[i] + rng.random(problem.dimension) * (prey - k * x[i])
                    elif phase == 1:  # Cooperative/group hunting, Eq. (3)
                        k = int(rng.integers(1, 3))
                        candidate = mean + rng.random(problem.dimension) * (prey - k * mean)
                    else:  # Competition with weakest bird, Eq. (4)
                        k = int(rng.integers(1, 3))
                        candidate = x[i] + rng.random(problem.dimension) * (x[i] - k * worst)
                else:  # Relocation / ongoing search, Eq. (5)
                    candidate = x[i] + rng.random() * (
                        lo + rng.random(problem.dimension) * (hi - lo)
                    )
                candidate = _clip(candidate, lo, hi)
                value = evaluator.evaluate(candidate)
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                if value < best_f:
                    best_f, best_x = float(value), candidate.copy()
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace_point(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace_point(evaluator.nfe, best_f, x, lo, hi))
        return _finish(self.name, problem, seed, evaluator, best_x, best_f, start, trace, {
            "population_size": n, "finding_probability_Pi": self.finding_probability,
            "variant": "paper-derived BPBO equations (2)-(5)",
            "source": "https://doi.org/10.1007/s12065-025-01052-8",
            "validation_status": "paper-derived; author MATLAB BPBO.m parity pending",
        })


class DwarfMongooseOptimizationAlgorithm(OptimizationAlgorithm):
    """Paper-derived DMOA candidate; deviations in published MATLAB/Python sources are noted."""

    name = "DMOA"
    family = "swarm"
    description = "Dwarf Mongoose Optimization with alpha foraging, sleeping-mound scouting and babysitter exchange."
    minimum_population_size = 5

    def __init__(self, population_size: int = 30, babysitters: int = 3, peep: float = 2.0) -> None:
        if population_size < 5:
            raise ValueError("DMOA requires population_size >= 5")
        if not 1 <= babysitters < population_size - 1:
            raise ValueError("babysitters must be >=1 and smaller than population_size-1")
        if peep <= 0:
            raise ValueError("peep must be positive")
        self.population_size = int(population_size)
        self.babysitters = int(babysitters)
        self.peep = float(peep)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < 5:
            raise ValueError("DMOA requires max_evals >= 5")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(self.population_size, max_evals)
        nb = min(self.babysitters, max(1, n - 2))
        n_alpha = n - nb
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        fit = np.full(n, np.inf)
        counters = np.zeros(n_alpha, dtype=int)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, float | int | None]] = []
        max_iter = max(1, int(np.ceil(max_evals / max(1, 2 * n_alpha))))
        limit = max(1, int(round(0.6 * problem.dimension * nb)))
        interval = max(1, max_evals // 100)
        start = perf_counter()
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_f, best_x = float(fit[i]), x[i].copy()

        iteration = 0
        previous_phi = 0.0
        while evaluator.remaining:
            sm = np.zeros(n_alpha, dtype=float)
            old_fit = fit[:n_alpha].copy()
            # Alpha-group foraging: published DMOA uses Xi + phi * peep.
            for i in range(n_alpha):
                if not evaluator.remaining:
                    break
                candidate = _clip(x[i] + rng.uniform(-1.0, 1.0, problem.dimension) * self.peep, lo, hi)
                value = evaluator.evaluate(candidate)
                denom = max(abs(value), abs(old_fit[i]), 1e-14)
                sm[i] = (value - old_fit[i]) / denom
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                    counters[i] = 0
                else:
                    counters[i] += 1
                if value < best_f:
                    best_f, best_x = float(value), candidate.copy()
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace_point(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

            if not evaluator.remaining:
                break
            # Babysitter exchange: refresh over-stagnant alpha members.
            for i in range(n_alpha):
                if counters[i] >= limit and evaluator.remaining:
                    candidate = rng.uniform(lo, hi)
                    value = evaluator.evaluate(candidate)
                    x[i], fit[i], counters[i] = candidate, value, 0
                    if value < best_f:
                        best_f, best_x = float(value), candidate.copy()

            # Sleeping-mound scout move. The source literature prints an
            # ambiguous M expression; use the standard fitness-change weighted
            # population centroid and record this choice in metadata.
            phi = float(np.mean(sm)) if sm.size else 0.0
            weights = np.abs(sm) + 1e-12
            movement = np.average(x[:n_alpha], axis=0, weights=weights)
            cf = (1.0 - min(1.0, (iteration + 1) / max_iter)) ** (
                2.0 * min(1.0, (iteration + 1) / max_iter)
            )
            for i in range(n_alpha):
                if not evaluator.remaining:
                    break
                sign = -1.0 if phi > previous_phi else 1.0
                step = rng.random() * rng.uniform(-1.0, 1.0, problem.dimension)
                candidate = _clip(x[i] + sign * cf * step * (x[i] - movement), lo, hi)
                value = evaluator.evaluate(candidate)
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                if value < best_f:
                    best_f, best_x = float(value), candidate.copy()
            previous_phi = phi
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace_point(evaluator.nfe, best_f, x, lo, hi))
        return _finish(self.name, problem, seed, evaluator, best_x, best_f, start, trace, {
            "population_size": n, "babysitters": nb, "alpha_group_size": n_alpha,
            "peep": self.peep, "babysitter_exchange_limit": limit,
            "variant": "paper-derived DMOA; weighted-centroid interpretation of ambiguous M term",
            "source": "https://doi.org/10.1016/j.cma.2022.114570",
            "validation_status": "paper-derived; MATLAB/MEALPY source divergence unresolved",
        })


class SnakeOptimizer(OptimizationAlgorithm):
    """Original Snake Optimizer (SO), not a modified SO variant."""

    name = "SO"
    family = "swarm"
    description = "Original Snake Optimizer with food/temperature phases, male-female fight and mating dynamics."
    minimum_population_size = 4

    def __init__(self, population_size: int = 30, male_ratio: float = 0.5,
                 exploration_c2: float = 0.05, exploitation_c3: float = 2.0) -> None:
        if population_size < 4:
            raise ValueError("SO requires population_size >= 4")
        if not 0.3 <= male_ratio <= 0.7:
            raise ValueError("male_ratio must be in [0.3, 0.7]")
        self.population_size = int(population_size)
        self.male_ratio = float(male_ratio)
        self.c2 = float(exploration_c2)
        self.c3 = float(exploitation_c3)

    def optimize(self, problem: ContinuousProblem, *, seed: int, max_evals: int,
                 progress_callback: ProgressCallback | None = None) -> OptimizationResult:
        if max_evals < 4:
            raise ValueError("SO requires max_evals >= 4")
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lo, hi = problem.bounds()
        n = min(self.population_size, max_evals)
        nm = min(n - 1, max(1, int(round(n * self.male_ratio))))
        nf = n - nm
        x = rng.uniform(lo, hi, size=(n, problem.dimension))
        fit = np.full(n, np.inf)
        best_x, best_f = x[0].copy(), float("inf")
        trace: list[dict[str, float | int | None]] = []
        max_iter = max(1, int(np.ceil(max_evals / n)))
        interval = max(1, max_evals // 100)
        start = perf_counter()
        for i in range(n):
            if not evaluator.remaining:
                break
            fit[i] = evaluator.evaluate(x[i])
            if fit[i] < best_f:
                best_f, best_x = float(fit[i]), x[i].copy()

        iteration = 0
        while evaluator.remaining:
            male_idx = np.arange(nm)
            female_idx = np.arange(nm, n)
            if female_idx.size == 0:
                female_idx = male_idx[-1:]
            temp = float(np.exp(-iteration / max_iter))
            food_q = 0.5 * float(np.exp((iteration - max_iter) / max_iter))
            best_m = int(male_idx[np.argmin(fit[male_idx])])
            best_female = int(female_idx[np.argmin(fit[female_idx])])
            food = x[int(np.argmin(fit))].copy()

            mating_mode_occurred = False
            for i in range(n):
                if not evaluator.remaining:
                    break
                if food_q < 0.25:  # food-scarce exploration
                    group = male_idx if i < nm else female_idx
                    peer = int(rng.choice(group))
                    ai = _safe_exp_ratio(float(fit[peer]), float(fit[i]))
                    sign = -1.0 if rng.random() < 0.5 else 1.0
                    candidate = x[peer] + sign * self.c2 * ai * (
                        lo + rng.random(problem.dimension) * (hi - lo)
                    )
                elif temp > 0.6:  # hot environment: move toward food
                    sign = -1.0 if rng.random() < 0.5 else 1.0
                    candidate = food + sign * self.c3 * temp * rng.random(problem.dimension) * (food - x[i])
                else:  # cold environment: fight or mate
                    energy = 2.0 * rng.random() - 1.0  # E in [-1, 1], Table 4
                    if energy > 0.2:  # equivalent to the original rand > 0.6 test
                        if i < nm:
                            ability = _safe_exp_ratio(float(fit[best_female]), float(fit[i]))
                            candidate = x[i] + self.c3 * ability * rng.random(problem.dimension) * (food_q * x[best_female] - x[i])
                        else:
                            ability = _safe_exp_ratio(float(fit[best_m]), float(fit[i]))
                            candidate = x[i] + self.c3 * ability * rng.random(problem.dimension) * (food_q * x[best_m] - x[i])
                    else:
                        # Mating uses the corresponding male/female pair.
                        mating_mode_occurred = True
                        pair_index = i % max(1, min(nm, nf))
                        mate = nm + pair_index if i < nm else pair_index
                        ability = _safe_exp_ratio(float(fit[mate]), float(fit[i]))
                        candidate = x[i] + self.c3 * ability * rng.random(problem.dimension) * (food_q * x[mate] - x[i])
                candidate = _clip(candidate, lo, hi)
                value = evaluator.evaluate(candidate)
                if value < fit[i]:
                    x[i], fit[i] = candidate, value
                if value < best_f:
                    best_f, best_x = float(value), candidate.copy()
                if evaluator.nfe % interval == 0 or not evaluator.remaining:
                    point = _trace_point(evaluator.nfe, best_f, x, lo, hi)
                    trace.append(point)
                    if progress_callback:
                        progress_callback({**point, "max_evals": max_evals})

            # Egg hatching is only possible after the mating branch; the
            # worst male and worst female are then independently replaced.
            if mating_mode_occurred and rng.integers(0, 2) == 1:
                for group in (male_idx, female_idx):
                    if evaluator.remaining and group.size:
                        worst = int(group[np.argmax(fit[group])])
                        candidate = rng.uniform(lo, hi)
                        value = evaluator.evaluate(candidate)
                        x[worst], fit[worst] = candidate, value
                        if value < best_f:
                            best_f, best_x = float(value), candidate.copy()
            iteration += 1

        if not trace or trace[-1]["nfe"] != evaluator.nfe:
            trace.append(_trace_point(evaluator.nfe, best_f, x, lo, hi))
        return _finish(self.name, problem, seed, evaluator, best_x, best_f, start, trace, {
            "population_size": n, "male_ratio": self.male_ratio,
            "male_count": nm, "female_count": nf, "variant": "original SO equations, paper-derived",
            "source": "https://doi.org/10.1016/j.knosys.2022.108320",
            "validation_status": "paper-derived; MATLAB parity not yet run",
            "notes": "Energy E is sampled in [-1,1]; E>0.2 reproduces the original rand>0.6 fight-mode decision. Egg replacement is applied only after mating, as in the original pseudocode.",
        })
