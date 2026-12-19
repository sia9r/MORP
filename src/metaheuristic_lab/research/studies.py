# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RESEARCH-STUDIES-0110

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean, median, stdev
from threading import Lock
from time import perf_counter
from typing import Any, Callable
import inspect
import json
import math

import numpy as np
from scipy.stats import spearmanr

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.statistics.inference import bootstrap_mean_ci, paired_effect_size
from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired


STUDY_TYPES = {"sensitivity", "tuning", "interaction", "ablation", "robustness"}
MAX_TASKS = 1200
MAX_TOTAL_EVALUATIONS = 50_000_000
MAX_TOTAL_COORDINATE_EVALUATIONS = 1_000_000_000


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                         encoding="utf-8")
    temporary.replace(path)


def _parameter_names(factory: Callable[..., Any]) -> set[str]:
    signature = inspect.signature(factory)
    return {
        name for name, parameter in signature.parameters.items()
        if name != "self" and parameter.kind not in {
            inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD
        }
    }


def _numeric_values(values: Any, label: str, *, minimum: int = 2) -> list[int | float]:
    if not isinstance(values, list) or len(values) < minimum:
        raise ValueError(f"{label} must contain at least {minimum} numeric values")
    result: list[int | float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"{label} must contain only finite numeric values")
        result.append(int(value) if isinstance(value, int) else float(value))
    if len(result) > 100:
        raise ValueError(f"{label} may contain at most 100 values")
    if len({float(value) for value in result}) != len(result):
        raise ValueError(f"{label} values must be unique")
    return result


def _base_parameters(factory: Callable[..., Any], population_size: int) -> dict[str, Any]:
    return {"population_size": population_size} if "population_size" in _parameter_names(factory) else {}


def _validate_parameters(factory: Callable[..., Any], parameters: dict[str, Any]) -> dict[str, Any]:
    allowed = _parameter_names(factory)
    unknown = sorted(set(parameters) - allowed)
    if unknown:
        raise ValueError(f"unsupported algorithm parameters: {', '.join(unknown)}")
    clean: dict[str, Any] = {}
    for key, value in parameters.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"parameter {key!r} must be a finite number")
        clean[key] = int(value) if isinstance(value, int) else float(value)
    return clean


def _build_variants(config: dict[str, Any], factory: Callable[..., Any]) -> list[dict[str, Any]]:
    base = _base_parameters(factory, int(config["population_size"]))
    kind = config["study_type"]

    if kind == "sensitivity":
        parameter = str(config.get("parameter") or "")
        if parameter not in _parameter_names(factory):
            raise ValueError(f"unknown parameter for {config['algorithm']}: {parameter}")
        values = _numeric_values(config.get("values"), "values")
        return [
            {"id": f"{parameter}={value}", "label": f"{parameter} = {value}",
             "parameters": {**base, parameter: value}, "factor_values": {parameter: value}}
            for value in values
        ]

    if kind == "tuning":
        space = config.get("parameter_space")
        if not isinstance(space, dict) or not space:
            raise ValueError("parameter_space must be a non-empty object of parameter value lists")
        names = sorted(space)
        invalid = set(names) - _parameter_names(factory)
        if invalid:
            raise ValueError(f"unknown tuning parameters: {', '.join(sorted(invalid))}")
        choices = [_numeric_values(space[name], f"parameter_space.{name}") for name in names]
        total_combinations = math.prod(len(values) for values in choices)
        trial_count = int(config.get("trials", 20))
        if trial_count < 1 or trial_count > 200:
            raise ValueError("trials must be between 1 and 200")
        if total_combinations <= trial_count:
            combinations = list(product(*choices))
        else:
            rng = np.random.default_rng(int(config["seed"]) + 991)
            selected: set[tuple[int, ...]] = set()
            while len(selected) < trial_count:
                selected.add(tuple(int(rng.integers(len(values))) for values in choices))
            combinations = [
                tuple(choices[column][index] for column, index in enumerate(indices))
                for indices in sorted(selected)
            ]
        return [
            {
                "id": f"candidate_{index + 1:03d}",
                "label": f"Candidate {index + 1}",
                "parameters": {**base, **dict(zip(names, values))},
                "factor_values": dict(zip(names, values)),
            }
            for index, values in enumerate(combinations)
        ]

    if kind == "interaction":
        parameter_a = str(config.get("parameter_a") or "")
        parameter_b = str(config.get("parameter_b") or "")
        if parameter_a == parameter_b:
            raise ValueError("interaction parameters must be different")
        allowed = _parameter_names(factory)
        if parameter_a not in allowed or parameter_b not in allowed:
            raise ValueError("both interaction parameters must exist in the algorithm constructor")
        values_a = _numeric_values(config.get("values_a"), "values_a")
        values_b = _numeric_values(config.get("values_b"), "values_b")
        if len(values_a) * len(values_b) * int(config["runs"]) > MAX_TASKS:
            raise ValueError(f"interaction study exceeds the {MAX_TASKS}-task safety limit")
        return [
            {
                "id": f"{parameter_a}={a}|{parameter_b}={b}",
                "label": f"{parameter_a}={a}, {parameter_b}={b}",
                "parameters": {**base, parameter_a: a, parameter_b: b},
                "factor_values": {parameter_a: a, parameter_b: b},
            }
            for a, b in product(values_a, values_b)
        ]

    if kind == "ablation":
        variants = config.get("variants")
        if not isinstance(variants, list) or len(variants) < 2:
            raise ValueError("ablation requires at least two variants")
        if len(variants) > 200:
            raise ValueError("ablation may contain at most 200 explicit variants")
        result = []
        seen: set[str] = set()
        for item in variants:
            if not isinstance(item, dict):
                raise ValueError("each ablation variant must be an object")
            variant_id = str(item.get("id", "")).strip()
            if not variant_id or variant_id in seen:
                raise ValueError("ablation variant ids must be non-empty and unique")
            seen.add(variant_id)
            parameters = _validate_parameters(factory, item.get("parameters", {}))
            result.append({
                "id": variant_id,
                "label": str(item.get("label") or variant_id),
                "parameters": {**base, **parameters},
                "factor_values": parameters,
            })
        if "baseline" not in seen:
            result.insert(0, {
                "id": "baseline", "label": "Baseline",
                "parameters": dict(base), "factor_values": {},
            })
        return result

    if kind == "robustness":
        overrides = _validate_parameters(factory, config.get("parameters", {}))
        return [{
            "id": "baseline", "label": "Baseline",
            "parameters": {**base, **overrides}, "factor_values": overrides,
        }]

    raise ValueError(f"unsupported study_type: {kind}")


def _summarize_group(
    variant: dict[str, Any],
    rows: list[dict[str, Any]],
    *,
    confidence: float,
    seed: int,
) -> dict[str, Any]:
    values = [float(row["best_fitness"]) for row in rows]
    runtimes = [float(row["runtime_seconds"]) for row in rows]
    ci = bootstrap_mean_ci(values, confidence=confidence, seed=seed)
    return {
        "variant_id": variant["id"],
        "label": variant["label"],
        "parameters": variant["factor_values"],
        "effective_parameters": variant["parameters"],
        "runs": len(values),
        "best_fitness": min(values),
        "worst_fitness": max(values),
        "mean_fitness": mean(values),
        "median_fitness": median(values),
        "std_fitness": stdev(values) if len(values) > 1 else 0.0,
        "mean_ci": ci,
        "success_count": sum(int(row["success"]) for row in rows),
        "success_rate": mean(int(row["success"]) for row in rows),
        "mean_runtime_seconds": mean(runtimes),
        "mean_nfe": mean(int(row["nfe"]) for row in rows),
        "values": values,
    }


def _aggregate(
    config: dict[str, Any],
    variants: list[dict[str, Any]],
    observations: list[dict[str, Any]],
) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {item["id"]: [] for item in variants}
    for row in observations:
        grouped[row["variant_id"]].append(row)
    summaries = [
        _summarize_group(
            variant,
            sorted(grouped[variant["id"]], key=lambda row: row["seed"]),
            confidence=float(config.get("confidence", 0.95)),
            seed=int(config["seed"]) + index,
        )
        for index, variant in enumerate(variants)
    ]
    for summary in summaries:
        summary.pop("values", None)

    kind = config["study_type"]
    analysis: dict[str, Any] = {}
    if kind == "sensitivity":
        parameter = str(config["parameter"])
        x = np.asarray([float(item["parameters"][parameter]) for item in summaries])
        y = np.asarray([float(item["mean_fitness"]) for item in summaries])
        correlation = None
        if x.size >= 3 and np.unique(x).size > 1 and np.unique(y).size > 1:
            correlation = float(spearmanr(x, y).statistic)
        analysis = {
            "parameter": parameter,
            "spearman_rho_parameter_vs_mean_fitness": correlation,
            "interpretation": "Descriptive monotonic association across the tested values; not a causal effect estimate.",
        }
    elif kind == "tuning":
        best = min(summaries, key=lambda item: item["mean_fitness"])
        analysis = {
            "best_variant_id": best["variant_id"],
            "best_parameters": best["parameters"],
            "best_configuration": best["effective_parameters"],
            "best_mean_fitness": best["mean_fitness"],
            "selection_rule": "lowest mean final fitness over the configured common seed set",
            "confirmation_recommended": True,
        }
    elif kind == "interaction":
        parameter_a, parameter_b = str(config["parameter_a"]), str(config["parameter_b"])
        levels_a = sorted({float(item["parameters"][parameter_a]) for item in summaries})
        levels_b = sorted({float(item["parameters"][parameter_b]) for item in summaries})
        contrast = None
        if len(levels_a) == 2 and len(levels_b) == 2:
            cells = {
                (float(item["parameters"][parameter_a]), float(item["parameters"][parameter_b])): item["mean_fitness"]
                for item in summaries
            }
            a0, a1 = levels_a
            b0, b1 = levels_b
            contrast = float((cells[(a1, b1)] - cells[(a1, b0)]) -
                             (cells[(a0, b1)] - cells[(a0, b0)]))
        analysis = {
            "parameter_a": parameter_a,
            "parameter_b": parameter_b,
            "difference_in_differences_2x2": contrast,
            "note": "The contrast is defined only for a complete 2×2 design and is descriptive on the objective scale.",
        }
    elif kind == "ablation":
        by_id = {item["variant_id"]: item for item in summaries}
        raw_by_id = {item["id"]: item for item in variants}
        baseline = by_id.get("baseline")
        effects = []
        if baseline:
            baseline_rows = {row["seed"]: row for row in grouped["baseline"]}
            for item in summaries:
                if item["variant_id"] == "baseline":
                    continue
                candidate_rows = {row["seed"]: row for row in grouped[item["variant_id"]]}
                common = sorted(set(baseline_rows) & set(candidate_rows))
                if len(common) >= 2:
                    paired = paired_effect_size(
                        [baseline_rows[s]["best_fitness"] for s in common],
                        [candidate_rows[s]["best_fitness"] for s in common],
                        seed=int(config["seed"]) + len(effects),
                    )
                    test = wilcoxon_paired(
                        [baseline_rows[s]["best_fitness"] for s in common],
                        [candidate_rows[s]["best_fitness"] for s in common],
                    )
                    effects.append({
                        "variant_id": item["variant_id"],
                        "baseline_id": "baseline",
                        **paired,
                        "wilcoxon_p_value": test["p_value"],
                        "rank_biserial": test["rank_biserial"],
                    })
        analysis = {"baseline": "baseline", "paired_effects": effects}
    elif kind == "robustness":
        summary = summaries[0]
        values = np.asarray([row["best_fitness"] for row in grouped["baseline"]], dtype=float)
        q10, q90 = np.quantile(values, [0.1, 0.9]).tolist()
        mean_value = float(np.mean(values))
        sd_value = float(np.std(values, ddof=1)) if values.size > 1 else 0.0
        analysis = {
            "seed_count": int(values.size),
            "q10_fitness": float(q10),
            "q90_fitness": float(q90),
            "coefficient_of_variation": float(sd_value / abs(mean_value)) if abs(mean_value) > 1e-15 else None,
            "mean_ci": summary["mean_ci"],
            "interpretation": "Seed-to-seed dispersion under this fixed problem, configuration and evaluation budget.",
        }

    return {
        "schema_version": "1.0",
        "study_type": kind,
        "algorithm": config["algorithm"],
        "benchmark": config["benchmark"],
        "protocol": {
            "dimension": int(config["dimension"]),
            "max_evals": int(config["max_evals"]),
            "population_size": int(config["population_size"]),
            "runs_per_variant": len({row["seed"] for row in observations}),
            "base_seed": int(config["seed"]),
            "seed_policy": "common seed sequence across compared configurations",
            "workers": int(config.get("workers", 1)),
            "confidence_level": float(config.get("confidence", 0.95)),
        },
        "variant_count": len(variants),
        "task_count": len(observations),
        "groups": summaries,
        "analysis": analysis,
        "observations": observations,
        "scientific_cautions": [
            "Sensitivity and interaction results describe only the tested parameter values and benchmark.",
            "The tuning winner is selected on the same seeds used for scoring; confirm it on fresh seeds before reporting it as a final configuration.",
            "Bootstrap intervals quantify run-to-run uncertainty under this protocol; they do not establish global optimality.",
            "Parallel execution preserves per-task seeds but wall-clock timings may vary with system load.",
        ],
    }


def run_research_study(
    config: dict[str, Any],
    output_dir: str | Path,
    *,
    resume: bool = False,
    progress_callback: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Run a parameter/research study with deterministic seeds and resumable task checkpoints."""
    normalized = dict(config)
    kind = str(normalized.get("study_type", ""))
    if kind not in STUDY_TYPES:
        raise ValueError(f"study_type must be one of {sorted(STUDY_TYPES)}")
    required = ("algorithm", "benchmark", "dimension", "max_evals", "population_size", "seed", "runs")
    missing = [key for key in required if key not in normalized]
    if missing:
        raise ValueError(f"missing research configuration fields: {', '.join(missing)}")
    if int(normalized["dimension"]) < 2 or int(normalized["max_evals"]) < 4:
        raise ValueError("dimension must be >= 2 and max_evals >= 4")
    if int(normalized["population_size"]) < 2 or int(normalized["runs"]) < 2:
        raise ValueError("population_size and runs must be >= 2")
    if int(normalized["seed"]) < 0:
        raise ValueError("seed must be non-negative")
    if not math.isfinite(float(normalized.get("success_tolerance", 1e-8))) or float(normalized.get("success_tolerance", 1e-8)) < 0:
        raise ValueError("success_tolerance must be finite and non-negative")
    workers = int(normalized.get("workers", 1))
    if not 1 <= workers <= 16:
        raise ValueError("workers must be between 1 and 16")
    confidence = float(normalized.get("confidence", 0.95))
    if not 0.8 <= confidence < 1.0:
        raise ValueError("confidence must be in [0.8, 1)")
    if int(normalized["runs"]) > 200:
        raise ValueError("runs must be <= 200")

    algorithm_registry = get_algorithm_registry()
    algorithm_name = str(normalized["algorithm"])
    if algorithm_name not in algorithm_registry.names():
        raise ValueError(f"unknown algorithm: {algorithm_name}")
    factory = algorithm_registry.factory(algorithm_name)
    benchmark_registry = get_benchmark_registry(int(normalized["dimension"]), include_opfunu=True)
    benchmark_name = str(normalized["benchmark"])
    if benchmark_name not in benchmark_registry:
        raise ValueError(f"unknown benchmark: {benchmark_name}")
    problem = benchmark_registry[benchmark_name]
    variants = _build_variants(normalized, factory)
    if len(variants) * int(normalized["runs"]) > MAX_TASKS:
        raise ValueError(f"study exceeds the {MAX_TASKS}-task safety limit")

    if kind == "robustness":
        explicit_seeds = normalized.get("seeds")
        seeds = [int(value) for value in explicit_seeds] if explicit_seeds else [
            int(normalized["seed"]) + index for index in range(int(normalized["runs"]))
        ]
        if len(seeds) < 2 or len(set(seeds)) != len(seeds):
            raise ValueError("robustness seeds must contain at least two unique integers")
        if len(seeds) > 200 or any(seed < 0 for seed in seeds):
            raise ValueError("robustness accepts at most 200 non-negative seeds")
    else:
        seeds = [int(normalized["seed"]) + index for index in range(int(normalized["runs"]))]

    tasks = [
        {
            "task_index": index,
            "variant_id": variant["id"],
            "parameters": variant["parameters"],
            "seed": seed,
        }
        for index, (variant, seed) in enumerate((v, s) for v in variants for s in seeds)
    ]
    if len(tasks) > MAX_TASKS:
        raise ValueError(f"study exceeds the {MAX_TASKS}-task safety limit")
    total_evaluations = len(tasks) * int(normalized["max_evals"])
    if total_evaluations > MAX_TOTAL_EVALUATIONS:
        raise ValueError(f"study exceeds the {MAX_TOTAL_EVALUATIONS} aggregate-NFE safety limit")
    if total_evaluations * int(normalized["dimension"]) > MAX_TOTAL_COORDINATE_EVALUATIONS:
        raise ValueError(
            f"study exceeds the {MAX_TOTAL_COORDINATE_EVALUATIONS} aggregate coordinate-evaluation safety limit"
        )

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    checkpoint_path = destination / "checkpoint.json"
    config_for_hash = {key: value for key, value in normalized.items() if key not in {"study_id", "resume"}}
    config_hash = sha256(_canonical(config_for_hash).encode("utf-8")).hexdigest()

    if resume:
        if not checkpoint_path.is_file():
            raise ValueError("no checkpoint exists for this study")
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if checkpoint.get("config_hash") != config_hash:
            raise ValueError("resume configuration does not match the saved checkpoint")
        completed_rows = list(checkpoint.get("completed_tasks", []))
    else:
        if checkpoint_path.exists():
            raise ValueError("study checkpoint already exists; use resume=True or a new study id")
        completed_rows = []
        checkpoint = {
            "schema_version": "1.0",
            "config_hash": config_hash,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "total_tasks": len(tasks),
            "completed_tasks": [],
            "status": "running",
        }
        _atomic_json(checkpoint_path, checkpoint)

    completed_ids = {int(row["task_index"]) for row in completed_rows}
    remaining = [task for task in tasks if task["task_index"] not in completed_ids]
    variant_lookup = {item["id"]: item for item in variants}
    started = perf_counter()
    write_lock = Lock()

    def execute(task: dict[str, Any]) -> dict[str, Any]:
        algorithm = algorithm_registry.create(algorithm_name, **task["parameters"])
        result = algorithm.optimize(problem, seed=int(task["seed"]), max_evals=int(normalized["max_evals"]))
        optimum = float(problem.optimum)
        error = abs(float(result.best_fitness) - optimum)
        tolerance = float(normalized.get("success_tolerance", 1e-8))
        return {
            "task_index": int(task["task_index"]),
            "variant_id": task["variant_id"],
            "parameters": task["parameters"],
            "seed": int(task["seed"]),
            "best_fitness": float(result.best_fitness),
            "reference_optimum": optimum,
            "absolute_error": error,
            "success": int(error <= tolerance),
            "nfe": int(result.nfe),
            "runtime_seconds": float(result.runtime_seconds),
        }

    def persist(status: str) -> None:
        checkpoint.update({
            "updated_at_utc": datetime.now(timezone.utc).isoformat(),
            "completed_tasks": sorted(completed_rows, key=lambda row: int(row["task_index"])),
            "completed_count": len(completed_rows),
            "status": status,
        })
        _atomic_json(checkpoint_path, checkpoint)

    try:
        if workers == 1:
            iterator = ((task, execute(task)) for task in remaining)
            for task, row in iterator:
                completed_rows.append(row)
                persist("running")
                if progress_callback:
                    progress_callback({
                        "event": "task_completed",
                        "completed_tasks": len(completed_rows),
                        "total_tasks": len(tasks),
                        "task": task,
                    })
        else:
            with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="morp-research") as pool:
                future_to_task = {pool.submit(execute, task): task for task in remaining}
                for future in as_completed(future_to_task):
                    task = future_to_task[future]
                    row = future.result()
                    completed_rows.append(row)
                    persist("running")
                    if progress_callback:
                        progress_callback({
                            "event": "task_completed",
                            "completed_tasks": len(completed_rows),
                            "total_tasks": len(tasks),
                            "task": task,
                        })
    except Exception:
        persist("interrupted")
        raise

    completed_rows.sort(key=lambda row: int(row["task_index"]))
    result_payload = _aggregate(normalized, variants, completed_rows)
    result_payload["study_id"] = destination.name
    result_payload["elapsed_seconds_this_attempt"] = perf_counter() - started
    result_payload["resumed"] = bool(resume)
    (destination / "research_result.json").write_text(
        json.dumps(result_payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    persist("completed")
    return result_payload
