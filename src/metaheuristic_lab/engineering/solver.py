# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-SOLVER-0100

from __future__ import annotations

import inspect
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.engineering.base import EngineeringProblem


def solve_engineering_problem(
    problem: EngineeringProblem,
    *,
    algorithm_name: str = "PSO",
    seed: int = 2026,
    max_evals: int = 10_000,
    population_size: int = 30,
    penalty_method: str = "adaptive",
    penalty_factor: float = 1_000.0,
) -> dict[str, Any]:
    """Solve a constrained engineering design using the shared MORP optimizer API.

    The optimizer sees a bounded scalar penalty objective. The returned design is
    re-evaluated against the original engineering equations; feasibility is never
    inferred from the penalized fitness.
    """
    if max_evals < 1 or population_size < 2:
        raise ValueError("max_evals must be >= 1 and population_size must be >= 2")
    if penalty_method not in {"static", "adaptive", "death"}:
        raise ValueError("penalty_method must be static, adaptive or death")
    if not np.isfinite(penalty_factor) or penalty_factor <= 0:
        raise ValueError("penalty_factor must be finite and positive")

    registry = get_algorithm_registry()
    if algorithm_name not in registry.names():
        raise ValueError(f"unknown algorithm: {algorithm_name}")
    factory = registry.factory(algorithm_name)
    try:
        parameters = inspect.signature(factory).parameters
    except (TypeError, ValueError):
        parameters = {}
    kwargs = {"population_size": population_size} if "population_size" in parameters else {}
    optimizer = registry.create(algorithm_name, **kwargs)

    lower = np.asarray([v.lower for v in problem.variables], dtype=float)
    upper = np.asarray([v.upper for v in problem.variables], dtype=float)
    midpoint = problem.repair_vector((lower + upper) / 2.0)
    try:
        midpoint_eval = problem.evaluate_vector(midpoint)
        objective_scale = max(abs(midpoint_eval.objective), 1.0)
    except (ValueError, ArithmeticError, OverflowError):
        # A custom formula may be undefined at the box midpoint; this does not
        # prevent the optimizer from sampling other valid points.
        objective_scale = 1.0
    evaluations = 0

    def penalized_objective(vector: np.ndarray) -> float:
        nonlocal evaluations
        evaluations += 1
        try:
            evaluation = problem.evaluate_vector(vector)
        except (ValueError, ArithmeticError, OverflowError):
            return 1_000_000_000.0
        normalized_objective = evaluation.objective / objective_scale
        violation = evaluation.total_violation
        if penalty_method == "death":
            return normalized_objective if evaluation.feasible else 1_000_000.0 + violation
        coefficient = penalty_factor
        if penalty_method == "adaptive":
            coefficient *= 1.0 + 20.0 * min(1.0, evaluations / max_evals)
        return normalized_objective + coefficient * violation

    adapter = ContinuousProblem(
        name=f"Engineering: {problem.name}",
        dimension=len(problem.variables),
        lower_bound=lower,
        upper_bound=upper,
        objective=penalized_objective,
        optimum=0.0,
        family="engineering",
        metadata={"engineering_problem_id": problem.id, "penalty_method": penalty_method},
    )
    result = optimizer.optimize(adapter, seed=seed, max_evals=max_evals)
    evaluation = problem.evaluate_vector(result.best_position)
    return {
        "problem_id": problem.id,
        "problem_name": problem.name,
        "algorithm": algorithm_name,
        "seed": seed,
        "max_evals": max_evals,
        "nfe": result.nfe,
        "runtime_seconds": result.runtime_seconds,
        "penalty": {"method": penalty_method, "factor": penalty_factor},
        "penalized_fitness": result.best_fitness,
        **evaluation.to_dict(),
        "convergence": result.convergence,
        "scientific_note": (
            "The optimizer minimizes a scalar constraint-penalty surrogate. The reported "
            "objective and feasibility are recomputed from the original engineering model. "
            "A heuristic run is not a proof of global optimality."
        ),
    }
