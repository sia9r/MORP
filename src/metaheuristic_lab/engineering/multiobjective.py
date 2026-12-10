# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-MULTIOBJ-0100

from __future__ import annotations

from typing import Any
import numpy as np

from metaheuristic_lab.engineering.base import EngineeringProblem, EngineeringEvaluation


def _dominates(a: EngineeringEvaluation, b: EngineeringEvaluation) -> bool:
    if a.feasible != b.feasible:
        return a.feasible
    if not a.feasible and not b.feasible:
        return a.total_violation < b.total_violation - 1e-12
    av = np.asarray(list(a.objectives.values()), dtype=float)
    bv = np.asarray(list(b.objectives.values()), dtype=float)
    return bool(np.all(av <= bv) and np.any(av < bv))


def _nondominated_sort(evaluations: list[EngineeringEvaluation]) -> list[list[int]]:
    dominates: list[list[int]] = [[] for _ in evaluations]
    dominated_count = [0] * len(evaluations)
    fronts: list[list[int]] = [[]]
    for p, ep in enumerate(evaluations):
        for q, eq in enumerate(evaluations):
            if p == q:
                continue
            if _dominates(ep, eq):
                dominates[p].append(q)
            elif _dominates(eq, ep):
                dominated_count[p] += 1
        if dominated_count[p] == 0:
            fronts[0].append(p)
    index = 0
    while index < len(fronts) and fronts[index]:
        next_front: list[int] = []
        for p in fronts[index]:
            for q in dominates[p]:
                dominated_count[q] -= 1
                if dominated_count[q] == 0:
                    next_front.append(q)
        if next_front:
            fronts.append(next_front)
        index += 1
    return fronts


def _crowding(front: list[int], evaluations: list[EngineeringEvaluation]) -> dict[int, float]:
    distances = {index: 0.0 for index in front}
    if len(front) <= 2:
        return {index: float("inf") for index in front}
    names = list(evaluations[front[0]].objectives)
    for name in names:
        ordered = sorted(front, key=lambda i: evaluations[i].objectives[name])
        low = evaluations[ordered[0]].objectives[name]
        high = evaluations[ordered[-1]].objectives[name]
        distances[ordered[0]] = distances[ordered[-1]] = float("inf")
        if high - low <= 1e-15:
            continue
        for position in range(1, len(ordered) - 1):
            previous = evaluations[ordered[position - 1]].objectives[name]
            following = evaluations[ordered[position + 1]].objectives[name]
            distances[ordered[position]] += (following - previous) / (high - low)
    return distances


def _rank_and_crowding(
    evaluations: list[EngineeringEvaluation],
) -> tuple[dict[int, int], dict[int, float]]:
    fronts = _nondominated_sort(evaluations)
    ranks: dict[int, int] = {}
    crowding: dict[int, float] = {}
    for rank, front in enumerate(fronts):
        distances = _crowding(front, evaluations)
        for index in front:
            ranks[index] = rank
            crowding[index] = distances[index]
    return ranks, crowding


def run_nsga2(
    problem: EngineeringProblem,
    *,
    seed: int = 2026,
    population_size: int = 80,
    max_evals: int = 8_000,
    crossover_probability: float = 0.9,
    mutation_probability: float | None = None,
    eta_c: float = 15.0,
    eta_m: float = 20.0,
) -> dict[str, Any]:
    """Run a bounded NSGA-II search with feasibility-first constraint domination."""
    if population_size < 4:
        raise ValueError("NSGA-II population_size must be at least 4")
    if max_evals < population_size:
        raise ValueError("max_evals must be at least population_size")
    if len(problem.objective_values({
        v.name: v.repair((v.lower + v.upper) / 2.0) for v in problem.variables
    })) < 2:
        raise ValueError("NSGA-II requires a problem with at least two objectives")
    if not 0 <= crossover_probability <= 1:
        raise ValueError("crossover_probability must be in [0, 1]")
    rng = np.random.default_rng(seed)
    lower = np.asarray([v.lower for v in problem.variables], dtype=float)
    upper = np.asarray([v.upper for v in problem.variables], dtype=float)
    dimension = len(problem.variables)
    if mutation_probability is not None and not 0.0 <= mutation_probability <= 1.0:
        raise ValueError("mutation_probability must be in [0, 1]")
    if not np.isfinite(eta_c) or eta_c <= 0 or not np.isfinite(eta_m) or eta_m <= 0:
        raise ValueError("eta_c and eta_m must be finite and positive")
    mutation_probability = (
        1.0 / dimension if mutation_probability is None else mutation_probability
    )

    def evaluate(vector: np.ndarray) -> EngineeringEvaluation:
        repaired = problem.repair_vector(vector)
        return problem.evaluate({v.name: x for v, x in zip(problem.variables, repaired)})

    population = [rng.uniform(lower, upper) for _ in range(population_size)]
    evaluations = [evaluate(individual) for individual in population]
    nfe = population_size

    def tournament(ranks: dict[int, int], crowding: dict[int, float]) -> int:
        a, b = rng.integers(0, len(population), size=2)
        if ranks[int(a)] < ranks[int(b)]:
            return int(a)
        if ranks[int(b)] < ranks[int(a)]:
            return int(b)
        return int(a if crowding[int(a)] >= crowding[int(b)] else b)

    while nfe < max_evals:
        ranks, crowding = _rank_and_crowding(evaluations)
        offspring: list[np.ndarray] = []
        while len(offspring) < population_size and nfe + len(offspring) < max_evals:
            p1 = population[tournament(ranks, crowding)].copy()
            p2 = population[tournament(ranks, crowding)].copy()
            c1, c2 = p1.copy(), p2.copy()
            if rng.random() < crossover_probability:
                for j in range(dimension):
                    variable_kind = problem.variables[j].kind
                    if variable_kind == "binary":
                        if rng.random() < 0.5:
                            c1[j], c2[j] = p2[j], p1[j]
                        continue
                    if rng.random() > 0.5 or abs(p1[j] - p2[j]) < 1e-14:
                        continue
                    x1, x2 = sorted((p1[j], p2[j]))
                    rand = rng.random()
                    beta = 1.0 + 2.0 * (x1 - lower[j]) / max(x2 - x1, 1e-14)
                    alpha = 2.0 - beta ** (-(eta_c + 1.0))
                    if rand <= 1.0 / alpha:
                        betaq = (rand * alpha) ** (1.0 / (eta_c + 1.0))
                    else:
                        betaq = (1.0 / (2.0 - rand * alpha)) ** (1.0 / (eta_c + 1.0))
                    child1 = 0.5 * ((x1 + x2) - betaq * (x2 - x1))
                    beta = 1.0 + 2.0 * (upper[j] - x2) / max(x2 - x1, 1e-14)
                    alpha = 2.0 - beta ** (-(eta_c + 1.0))
                    if rand <= 1.0 / alpha:
                        betaq = (rand * alpha) ** (1.0 / (eta_c + 1.0))
                    else:
                        betaq = (1.0 / (2.0 - rand * alpha)) ** (1.0 / (eta_c + 1.0))
                    child2 = 0.5 * ((x1 + x2) + betaq * (x2 - x1))
                    if rng.random() < 0.5:
                        c1[j], c2[j] = child2, child1
                    else:
                        c1[j], c2[j] = child1, child2

            for child in (c1, c2):
                for j in range(dimension):
                    if rng.random() >= mutation_probability or upper[j] <= lower[j]:
                        continue
                    if problem.variables[j].kind == "binary":
                        child[j] = 1.0 - child[j]
                        continue
                    delta1 = (child[j] - lower[j]) / (upper[j] - lower[j])
                    delta2 = (upper[j] - child[j]) / (upper[j] - lower[j])
                    rand = rng.random()
                    power = 1.0 / (eta_m + 1.0)
                    if rand < 0.5:
                        xy = 1.0 - delta1
                        val = 2.0 * rand + (1.0 - 2.0 * rand) * (xy ** (eta_m + 1.0))
                        deltaq = val**power - 1.0
                    else:
                        xy = 1.0 - delta2
                        val = 2.0 * (1.0 - rand) + 2.0 * (rand - 0.5) * (xy ** (eta_m + 1.0))
                        deltaq = 1.0 - val**power
                    child[j] += deltaq * (upper[j] - lower[j])
                offspring.append(np.asarray(problem.repair_vector(child), dtype=float))
                if len(offspring) >= population_size or nfe + len(offspring) >= max_evals:
                    break

        offspring_evaluations = [evaluate(individual) for individual in offspring]
        nfe += len(offspring_evaluations)
        combined_population = population + offspring
        combined_evaluations = evaluations + offspring_evaluations
        fronts = _nondominated_sort(combined_evaluations)
        next_population: list[np.ndarray] = []
        next_evaluations: list[EngineeringEvaluation] = []
        for front in fronts:
            if len(next_population) + len(front) <= population_size:
                selected = front
            else:
                distances = _crowding(front, combined_evaluations)
                selected = sorted(front, key=lambda i: distances[i], reverse=True)[
                    :population_size - len(next_population)
                ]
            next_population.extend(combined_population[i] for i in selected)
            next_evaluations.extend(combined_evaluations[i] for i in selected)
            if len(next_population) >= population_size:
                break
        population, evaluations = next_population, next_evaluations

    fronts = _nondominated_sort(evaluations)
    front = fronts[0] if fronts else list(range(len(evaluations)))
    candidates = [evaluations[index] for index in front]
    feasible = [item for item in candidates if item.feasible]
    selected = feasible if feasible else candidates
    selected.sort(key=lambda item: tuple(item.objectives.values()))
    return {
        "algorithm": "NSGA-II",
        "problem_id": problem.id,
        "problem_name": problem.name,
        "seed": seed,
        "population_size": population_size,
        "max_evals": max_evals,
        "nfe": nfe,
        "feasible_front_available": bool(feasible),
        "pareto_front": [item.to_dict() for item in selected],
        "front_size": len(selected),
        "scientific_note": (
            "Constraint-domination is feasibility-first; among infeasible candidates, lower "
            "normalized total violation is preferred. The returned set is the final population's "
            "non-dominated set, not a proof of the global Pareto front."
        ),
    }
