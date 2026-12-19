# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-326102E1EFC18709

from __future__ import annotations

import csv
import json
import inspect
from collections import defaultdict
from pathlib import Path
from statistics import mean, median, stdev
from typing import Callable, Any
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.benchmarks.pysoa_classical import pysoa_classical_benchmarks
from metaheuristic_lab.provenance import read_project_metadata, write_manifest
from metaheuristic_lab.experiments.planner import normalize_dimensions


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run_experiment_suite(
    *,
    algorithm_names: list[str],
    benchmark_names: list[str],
    dimension: int | list[int] = 30,
    runs: int = 5,
    max_evals: int = 15000,
    population_size: int = 30,
    base_seed: int = 2026,
    output_dir: str | Path = "results/experiment",
    success_tolerance: float = 1e-8,
    progress_callback: Callable[[dict[str, Any]], None] | None = None,
    algorithm_configurations: dict[str, dict[str, Any]] | None = None,
    experiment_metadata: dict[str, Any] | None = None,
    workers: int = 1,
) -> dict[str, Any]:
    """Execute a reproducible algorithm × benchmark × seed experiment matrix.

    The same seed sequence is reused across algorithms for each benchmark,
    enabling paired comparisons when the experimental design calls for them.
    """
    if not algorithm_names or not benchmark_names:
        raise ValueError("at least one algorithm and benchmark must be selected")
    if runs < 1 or max_evals < 1 or population_size < 2:
        raise ValueError("runs, max_evals and population_size must be positive")
    if isinstance(dimension, int):
        selected_dimensions = normalize_dimensions(dimension)
    else:
        if not dimension:
            raise ValueError("at least one dimension must be selected")
        selected_dimensions = normalize_dimensions(int(dimension[0]), dimension)
    registry_for_validation = get_algorithm_registry()
    for selected_id in algorithm_names:
        profile = (algorithm_configurations or {}).get(selected_id)
        base_name = str(profile["base_algorithm"]) if profile else selected_id
        if base_name not in registry_for_validation.names():
            raise ValueError(f"unknown algorithm: {base_name}")
        factory = registry_for_validation.factory(base_name)
        minimum = int(getattr(factory, "minimum_population_size", 1))
        try:
            signature = inspect.signature(factory).parameters
        except (TypeError, ValueError):
            signature = {}
        if "population_size" in signature:
            effective_size = int(
                (profile or {}).get("parameters", {}).get("population_size", population_size)
            )
            if effective_size < minimum:
                raise ValueError(
                    f"{base_name} requires population_size >= {minimum}"
                )
            if max_evals < minimum:
                raise ValueError(f"{base_name} requires max_evals >= {minimum}")
    if success_tolerance < 0:
        raise ValueError("success_tolerance must be non-negative")
    if not 1 <= int(workers) <= 16:
        raise ValueError("workers must be between 1 and 16")
    planned_runs = len(algorithm_names) * len(benchmark_names) * len(selected_dimensions) * int(runs)
    if planned_runs > 10000:
        raise ValueError("experiment exceeds the 10,000-run safety limit")
    if planned_runs * int(max_evals) > 100_000_000:
        raise ValueError("experiment exceeds the 100,000,000 aggregate-NFE safety limit")

    algorithm_registry = get_algorithm_registry()
    benchmark_registries = {
        value: get_benchmark_registry(value, include_opfunu=True, include_pysoa_classical=True) for value in selected_dimensions
    }
    algorithm_configurations = algorithm_configurations or {}
    available_algorithms = set(algorithm_registry.names()) | set(algorithm_configurations)
    unknown_algorithms = sorted(set(algorithm_names) - available_algorithms)
    if unknown_algorithms:
        raise ValueError(f"unknown algorithms: {', '.join(unknown_algorithms)}")
    for selected_dimension, registry in benchmark_registries.items():
        unknown_benchmarks = sorted(set(benchmark_names) - set(registry))
        if unknown_benchmarks:
            raise ValueError(
                f"unknown benchmarks at D={selected_dimension}: {', '.join(unknown_benchmarks)}"
            )

    # Fixed-dimensional paper functions (e.g. PySOA F14-F23) are executed
    # once at their declared dimension, not duplicated for each selected CEC D.
    benchmark_cells: list[tuple[int, str, Any, int]] = []
    fixed_seen: set[str] = set()
    for selected_dimension in selected_dimensions:
        benchmark_registry = benchmark_registries[selected_dimension]
        for benchmark_name in benchmark_names:
            problem = benchmark_registry[benchmark_name]
            is_fixed = bool(problem.metadata.get("dimension_fixed", False))
            if is_fixed and benchmark_name in fixed_seen:
                continue
            if is_fixed:
                fixed_seen.add(benchmark_name)
            benchmark_cells.append((
                selected_dimension, benchmark_name, problem,
                int(problem.dimension if is_fixed else selected_dimension),
            ))

    effective_runs = len(algorithm_names) * len(benchmark_cells) * runs
    if effective_runs > 10000:
        raise ValueError("experiment exceeds the 10,000-run safety limit")
    if effective_runs * int(max_evals) > 100_000_000:
        raise ValueError("experiment exceeds the 100,000,000 aggregate-NFE safety limit")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    run_rows: list[dict[str, Any]] = []
    convergence_rows: list[dict[str, Any]] = []
    total = effective_runs
    completed_state = {"count": 0}
    progress_lock = Lock()
    tasks: list[dict[str, Any]] = []
    task_index = 0

    for selected_dimension, benchmark_name, problem, actual_dimension in benchmark_cells:
        for algorithm_name in algorithm_names:
                profile = algorithm_configurations.get(algorithm_name)
                if profile:
                    base_algorithm = str(profile["base_algorithm"])
                    algorithm_label = str(profile["name"])
                    kwargs = dict(profile["parameters"])
                else:
                    base_algorithm = algorithm_name
                    algorithm_label = algorithm_name
                    kwargs = {}
                    try:
                        factory_parameters = inspect.signature(
                            algorithm_registry.factory(base_algorithm)
                        ).parameters
                    except (TypeError, ValueError):
                        factory_parameters = {}
                    if "population_size" in factory_parameters:
                        kwargs["population_size"] = population_size
                if base_algorithm not in algorithm_registry.names():
                    raise ValueError(f"unknown base algorithm for {algorithm_name}: {base_algorithm}")

                for run_index in range(runs):
                    run_problem = problem
                    if problem.metadata.get("noise_model") == "stochastic":
                        # Reinitialize the noisy objective per run and reuse the same
                        # noise stream for each algorithm at the same run index (CRN).
                        run_problem = pysoa_classical_benchmarks(
                            noise_seed=int(base_seed + run_index)
                        )[benchmark_name]
                    tasks.append({
                        "task_index": task_index,
                        "problem": run_problem,
                        "benchmark_name": benchmark_name,
                        "dimension": actual_dimension,
                        "selected_dimension": selected_dimension,
                        "algorithm_name": algorithm_name,
                        "algorithm_label": algorithm_label,
                        "base_algorithm": base_algorithm,
                        "kwargs": kwargs,
                        "run_index": run_index,
                        "seed": int(base_seed + run_index),
                    })
                    task_index += 1

    def execute(task: dict[str, Any]):
        problem = task["problem"]
        algorithm_name = task["algorithm_name"]
        algorithm_label = task["algorithm_label"]
        benchmark_name = task["benchmark_name"]
        selected_dimension = task["dimension"]
        run_index = task["run_index"]
        seed = task["seed"]
        with progress_lock:
            completed = completed_state["count"]
        if progress_callback:
            progress_callback({
                "event": "run_started",
                "completed_runs": completed,
                "total_runs": total,
                "algorithm": algorithm_label,
                "algorithm_id": algorithm_name,
                "function": benchmark_name,
                "dimension": selected_dimension,
                "run": run_index + 1,
                "seed": seed,
                "nfe": 0,
                "max_evals": max_evals,
            })

        algorithm = algorithm_registry.create(task["base_algorithm"], **task["kwargs"])

        def optimizer_progress(point):
            if progress_callback:
                with progress_lock:
                    completed_snapshot = completed_state["count"]
                progress_callback({
                    "event": "optimizer_progress",
                    "completed_runs": completed_snapshot,
                    "total_runs": total,
                    "algorithm": algorithm_label,
                    "algorithm_id": algorithm_name,
                    "function": benchmark_name,
                    "dimension": selected_dimension,
                    "run": run_index + 1,
                    "seed": seed,
                    **point,
                })

        result = algorithm.optimize(
            problem, seed=seed, max_evals=max_evals,
            progress_callback=optimizer_progress if progress_callback else None,
        )
        run_row = {
            "algorithm": algorithm_label,
            "algorithm_id": algorithm_name,
            "base_algorithm": task["base_algorithm"],
            "algorithm_parameters": json.dumps(result.metadata, sort_keys=True),
            "function": benchmark_name,
            "dimension": selected_dimension,
            "run": run_index + 1,
            "seed": seed,
            "best_fitness": result.best_fitness,
            "reference_optimum": problem.optimum,
            "absolute_error": abs(result.best_fitness - problem.optimum),
            "success": int(abs(result.best_fitness - problem.optimum) <= success_tolerance),
            "nfe": result.nfe,
            "runtime_seconds": result.runtime_seconds,
            "best_position": json.dumps(result.best_position.tolist()),
        }
        convergence = [{
            "algorithm": algorithm_label,
            "algorithm_id": algorithm_name,
            "function": benchmark_name,
            "dimension": selected_dimension,
            "run": run_index + 1,
            "seed": seed,
            "nfe": point["nfe"],
            "best_so_far": point["best_so_far"],
            "population_diversity": point.get("population_diversity"),
        } for point in result.convergence]
        with progress_lock:
            completed_state["count"] += 1
            completed = completed_state["count"]
        if progress_callback:
            progress_callback({
                "event": "run_completed",
                "completed_runs": completed,
                "total_runs": total,
                "algorithm": algorithm_label,
                "algorithm_id": algorithm_name,
                "function": benchmark_name,
                "dimension": selected_dimension,
                "run": run_index + 1,
                "seed": seed,
                "nfe": result.nfe,
                "max_evals": max_evals,
                "best_fitness": result.best_fitness,
                "runtime_seconds": result.runtime_seconds,
            })
        return task["task_index"], run_row, convergence

    if int(workers) == 1:
        completed_results = [execute(task) for task in tasks]
    else:
        with ThreadPoolExecutor(max_workers=int(workers), thread_name_prefix="morp-batch") as pool:
            completed_results = list(pool.map(execute, tasks))

    for _, run_row, convergence in sorted(completed_results, key=lambda item: item[0]):
        run_rows.append(run_row)
        convergence_rows.extend(convergence)

    grouped: dict[tuple[str, str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in run_rows:
        grouped[(row["algorithm"], row["function"], int(row["dimension"]))].append(row)

    summary_rows: list[dict[str, Any]] = []
    for (algorithm_name, function_name, selected_dimension), rows in grouped.items():
        values = [float(row["best_fitness"]) for row in rows]
        errors = [float(row["absolute_error"]) for row in rows]
        times = [float(row["runtime_seconds"]) for row in rows]
        summary_rows.append({
            "algorithm": algorithm_name,
            "function": function_name,
            "dimension": selected_dimension,
            "best": min(values),
            "worst": max(values),
            "mean": mean(values),
            "median": median(values),
            "std_sample": stdev(values) if len(values) > 1 else 0.0,
            "mean_absolute_error": mean(errors),
            "success_count": sum(int(row["success"]) for row in rows),
            "success_rate": mean(int(row["success"]) for row in rows),
            "runs": len(rows),
            "mean_runtime_seconds": mean(times),
            "mean_nfe": mean(int(row["nfe"]) for row in rows),
        })

    project_root = Path(__file__).resolve().parents[3]
    project_metadata = read_project_metadata(project_root)
    config = {
        "dimension": selected_dimensions[0],
        "dimensions": selected_dimensions,
        "runs": runs,
        "max_evals": max_evals,
        "population_size": population_size,
        "workers": int(workers),
        "base_seed": base_seed,
        "success_tolerance_absolute": success_tolerance,
        "algorithms": algorithm_names,
        "algorithm_configurations": algorithm_configurations,
        "benchmarks": benchmark_names,
        "seed_policy": "same seed sequence for each algorithm, benchmark and dimension",
        "platform_version": str(project_metadata.get("version", "unknown")),
        "experiment_metadata": experiment_metadata or {},
    }
    _write_csv(destination / "runs.csv", run_rows)
    _write_csv(destination / "convergence.csv", convergence_rows)
    _write_csv(destination / "summary.csv", summary_rows)
    (destination / "experiment_config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    output_files = ["runs.csv", "convergence.csv", "summary.csv", "experiment_config.json"]
    if (experiment_metadata or {}).get("study_type") == "pso_component_ablation":
        design = dict(experiment_metadata)
        (destination / "ablation_design.json").write_text(
            json.dumps(design, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        output_files.append("ablation_design.json")

    provenance = write_manifest(
        destination,
        artifact_type="experiment_result",
        project_metadata=project_metadata,
        context={
            "experiment_name": str((experiment_metadata or {}).get("experiment_name", destination.name)),
            "study_type": str((experiment_metadata or {}).get("study_type", "standard")),
            "dimension": selected_dimensions[0],
            "dimensions": selected_dimensions,
            "runs": runs,
            "max_evals": max_evals,
            "workers": int(workers),
            "base_seed": base_seed,
            "algorithms": algorithm_names,
            "benchmarks": benchmark_names,
            "seed_policy": "same seed sequence for each algorithm, benchmark and dimension",
        },
    )
    output_files.append("provenance.json")

    return {
        "output_dir": str(destination.resolve()),
        "provenance": provenance["artifact"],
        "total_runs": len(run_rows),
        "total_convergence_records": len(convergence_rows),
        "summary": summary_rows,
        "files": output_files,
    }
