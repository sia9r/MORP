# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-D25B956DA9A64AEA

"""Preflight planning and compatibility checks for universal experiments."""

from __future__ import annotations

import inspect
from typing import Any, Sequence

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.core.problem import ContinuousProblem

MAX_DIMENSIONS = 20
MAX_PLANNED_RUNS = 10_000
MAX_AGGREGATE_NFE = 100_000_000


def _supports_capability(
    declared: dict[str, Any],
    capabilities: dict[str, Any],
    key: str,
    expected: str,
    default: list[str],
) -> bool:
    values = declared.get(key, capabilities.get(key, default))
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, (list, tuple, set)):
        return False
    return expected in values


def normalize_dimensions(dimension: int, dimensions: Sequence[int] | None = None) -> list[int]:
    """Normalize the legacy single-dimension field and the new multi-dimension field."""
    values = [int(dimension)] if dimensions is None else [int(value) for value in dimensions]
    if not values:
        raise ValueError("at least one dimension must be selected")
    if len(values) > MAX_DIMENSIONS:
        raise ValueError(f"at most {MAX_DIMENSIONS} dimensions may be selected")
    if len(set(values)) != len(values):
        raise ValueError("dimension selections must be unique")
    invalid = [value for value in values if not 2 <= value <= 10000]
    if invalid:
        raise ValueError(f"dimensions must be between 2 and 10000: {invalid}")
    return values


def build_experiment_plan(
    *,
    algorithm_names: list[str],
    benchmark_names: list[str],
    dimension: int = 30,
    dimensions: Sequence[int] | None = None,
    runs: int = 5,
    max_evals: int = 15000,
    population_size: int = 30,
    algorithm_configurations: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a deterministic algorithm × suite/function × dimension matrix.

    This is a preflight only: it never instantiates optimizers or evaluates an
    objective function. Provider discovery is performed for each selected D.
    """
    if not algorithm_names or not benchmark_names:
        raise ValueError("at least one algorithm and benchmark must be selected")
    if len(set(algorithm_names)) != len(algorithm_names):
        raise ValueError("algorithm selections must be unique")
    if len(set(benchmark_names)) != len(benchmark_names):
        raise ValueError("benchmark selections must be unique")
    if runs < 1 or max_evals < 1 or population_size < 2:
        raise ValueError("runs, max_evals and population_size must be positive")

    selected_dimensions = normalize_dimensions(dimension, dimensions)
    configurations = algorithm_configurations or {}
    algorithms = get_algorithm_registry()
    benchmark_registries = {
        value: get_benchmark_registry(value, include_opfunu=True) for value in selected_dimensions
    }

    cells: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    fixed_problem_cells_seen: set[tuple[str, int]] = set()
    for selected_dimension in selected_dimensions:
        registry = benchmark_registries[selected_dimension]
        for benchmark_name in benchmark_names:
            problem = registry.get(benchmark_name)
            effective_dimension = (
                int(problem.dimension)
                if problem is not None and problem.metadata.get("dimension_fixed")
                else selected_dimension
            )
            if problem is not None and problem.metadata.get("dimension_fixed"):
                fixed_key = (benchmark_name, effective_dimension)
                if fixed_key in fixed_problem_cells_seen:
                    continue
                fixed_problem_cells_seen.add(fixed_key)
            for algorithm_name in algorithm_names:
                configuration = configurations.get(algorithm_name) or {}
                base_algorithm = str(configuration.get("base_algorithm", algorithm_name))
                reasons: list[str] = []
                if problem is None:
                    reasons.append(
                        f"Benchmark {benchmark_name!r} is not available at D={selected_dimension}."
                    )
                if base_algorithm not in algorithms.names():
                    reasons.append(f"Algorithm implementation {base_algorithm!r} is not registered.")
                else:
                    info = algorithms.info(base_algorithm)
                    capabilities = dict(info.capabilities or {})
                    declared = dict(capabilities.get("plugin_declared", {}))
                    if not _supports_capability(
                        declared, capabilities, "objective_modes", "single-objective", ["single-objective"]
                    ):
                        reasons.append("The current experiment runner supports single-objective algorithms only.")
                    if not _supports_capability(
                        declared, capabilities, "variable_types", "continuous", ["continuous"]
                    ):
                        reasons.append("The current experiment runner supports continuous variables only.")
                    if not _supports_capability(
                        declared, capabilities, "problem_interfaces", "ContinuousProblem", ["ContinuousProblem"]
                    ):
                        reasons.append("The algorithm does not declare ContinuousProblem compatibility.")
                    factory = algorithms.factory(base_algorithm)
                    minimum = int(capabilities.get(
                        "minimum_population_size", getattr(factory, "minimum_population_size", 1)
                    ))
                    try:
                        factory_signature = inspect.signature(factory).parameters
                    except (TypeError, ValueError):
                        factory_signature = {}
                    accepts_extra_kwargs = any(
                        item.kind == inspect.Parameter.VAR_KEYWORD
                        for item in factory_signature.values()
                    )
                    declared_parameters = {
                        str(item.get("key")) for item in getattr(info, "parameters", ())
                    }
                    unsupported_parameters = sorted(
                        declared_parameters - set(factory_signature)
                    ) if not accepts_extra_kwargs else []
                    if unsupported_parameters:
                        reasons.append(
                            "The parameter schema declares constructor keys not accepted by "
                            f"the implementation: {', '.join(unsupported_parameters)}."
                        )
                    params = dict(configuration.get("parameters", {}))
                    effective_population = int(params.get("population_size", population_size))
                    if effective_population < minimum:
                        reasons.append(
                            f"{base_algorithm} requires population_size >= {minimum}; got {effective_population}."
                        )
                    if max_evals < minimum:
                        reasons.append(f"{base_algorithm} requires max_evals >= {minimum}.")
                if problem is not None and not isinstance(problem, ContinuousProblem):
                    reasons.append("The selected benchmark does not implement ContinuousProblem.")

                cell = {
                    "algorithm_id": algorithm_name,
                    "base_algorithm": base_algorithm,
                    "benchmark": benchmark_name,
                    "suite": (
                        str(problem.metadata.get("suite", problem.family)) if problem is not None else None
                    ),
                    "dimension": effective_dimension,
                    "runs": int(runs),
                    "status": "incompatible" if reasons else "ready",
                    "reasons": reasons,
                }
                cells.append(cell)
                if reasons:
                    issues.append({
                        "algorithm_id": algorithm_name,
                        "benchmark": benchmark_name,
                        "dimension": selected_dimension,
                        "reasons": reasons,
                    })

    matrix_cells = len(cells)
    total_runs = matrix_cells * int(runs)
    aggregate_nfe = total_runs * int(max_evals)
    if total_runs > MAX_PLANNED_RUNS:
        issues.append({
            "scope": "experiment",
            "reasons": [f"Experiment exceeds the {MAX_PLANNED_RUNS:,}-run safety limit."],
        })
    if aggregate_nfe > MAX_AGGREGATE_NFE:
        issues.append({
            "scope": "experiment",
            "reasons": [
                f"Experiment exceeds the {MAX_AGGREGATE_NFE:,} aggregate-NFE safety limit."
            ],
        })

    ready_cells = sum(cell["status"] == "ready" for cell in cells)
    return {
        "schema_version": "1.0",
        "is_valid": not issues,
        "dimensions": selected_dimensions,
        "algorithms": list(algorithm_names),
        "benchmarks": list(benchmark_names),
        "counts": {
            "algorithm_count": len(algorithm_names),
            "benchmark_count": len(benchmark_names),
            "dimension_count": len(selected_dimensions),
            "matrix_cells": matrix_cells,
            "ready_cells": ready_cells,
            "incompatible_cells": matrix_cells - ready_cells,
            "runs_per_cell": int(runs),
            "total_runs": total_runs,
            "max_evals_per_run": int(max_evals),
            "aggregate_nfe_budget": aggregate_nfe,
        },
        "matrix": cells,
        "issues": issues,
        "safety_limits": {
            "max_dimensions": MAX_DIMENSIONS,
            "max_total_runs": MAX_PLANNED_RUNS,
            "max_aggregate_nfe": MAX_AGGREGATE_NFE,
        },
        "execution_note": (
            "A ready cell is a contract-level compatibility result, not a guarantee of algorithmic "
            "performance or independent scientific validation."
        ),
    }
