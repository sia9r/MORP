# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-82F5CA7625CDD4EA

from __future__ import annotations

import csv
import json
from itertools import combinations
from pathlib import Path
from statistics import mean, median, stdev
from typing import Any

import numpy as np
from scipy.stats import rankdata

from metaheuristic_lab.statistics.nonparametric import (
    friedman_test,
    holm_adjust,
    wilcoxon_paired,
)
from metaheuristic_lab.statistics.inference import bootstrap_mean_ci, paired_effect_size


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise ValueError(f"Required experiment file is missing: {path.name}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _number(row: dict[str, str], key: str, *, optional: bool = False) -> float | None:
    raw = row.get(key, "")
    if raw in (None, ""):
        if optional:
            return None
        raise ValueError(f"Missing numeric field '{key}' in experiment output")
    value = float(raw)
    if not np.isfinite(value):
        raise ValueError(f"Non-finite value in experiment field '{key}'")
    return value


def _algorithm_key(row: dict[str, str]) -> str:
    return row.get("algorithm_id") or row.get("algorithm") or "unknown"


def _safe_stat(function, *args):
    try:
        result = function(*args)
        if isinstance(result, dict):
            return {
                key: (None if isinstance(value, float) and not np.isfinite(value) else value)
                for key, value in result.items()
            }
        return result
    except (ValueError, FloatingPointError):
        return None


def _build_report(payload: dict[str, Any]) -> str:
    lines = [
        f"# MORP experiment analysis — {payload['experiment_name']}",
        "",
        "## Scope",
        "",
        f"- Algorithms: {payload['protocol']['algorithm_count']}",
        f"- Benchmarks: {payload['protocol']['benchmark_count']}",
        f"- Runs per algorithm/benchmark (nominal): {payload['protocol']['runs']}",
        f"- Dimensions: {', '.join(str(value) for value in payload['protocol'].get('dimensions', [payload['protocol']['dimension']]))}",
        f"- Objective-evaluation budget: {payload['protocol']['max_evals']}",
        f"- Seed policy: {payload['protocol']['seed_policy']}",
        "",
        "## Overall descriptive ranking",
        "",
        "Lower average rank is better. Each benchmark contributes one rank based on mean final fitness.",
        "",
        "| Rank | Algorithm | Average rank | Benchmarks ranked |",
        "|---:|---|---:|---:|",
    ]
    for item in payload["overall_ranking"]:
        lines.append(
            f"| {item['rank']} | {item['algorithm']} | {item['average_rank']:.3f} | {item['benchmarks_ranked']} |"
        )

    lines.extend([
        "",
        "## Per-benchmark descriptive summary",
        "",
        "| Benchmark | Algorithm | Runs | Mean final fitness | SD | 95% bootstrap CI | Success rate |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for item in payload["summary"]:
        lines.append(
            f"| {item['benchmark']} | {item['algorithm']} | {item['runs']} | "
            f"{item['mean_fitness']:.8g} | {item['std_fitness']:.5g} | "
            f"[{item['mean_ci']['lower']:.7g}, {item['mean_ci']['upper']:.7g}] | "
            f"{item['success_rate']:.1%} |"
        )

    lines.extend([
        "",
        "## Friedman tests",
        "",
        "| Benchmark | Treatments | Blocks | Statistic | Kendall W | p-value |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    if payload["friedman"]:
        for item in payload["friedman"]:
            statistic = "—" if item["statistic"] is None else f"{item['statistic']:.5g}"
            p_value = "—" if item["p_value"] is None else f"{item['p_value']:.5g}"
            kendall_w = "—" if item.get("kendall_w") is None else f"{item['kendall_w']:.4f}"
            lines.append(
                f"| {item['benchmark']} | {item['n_treatments']} | {item['n_blocks']} | "
                f"{statistic} | {kendall_w} | {p_value} |"
            )
    else:
        lines.append("| No eligible benchmark | — | — | — | — | — |")

    lines.extend([
        "",
        "## Paired Wilcoxon comparisons with Holm correction",
        "",
        "Difference is first algorithm minus second algorithm. Since this is minimization, a positive difference favours the second algorithm. Positive rank-biserial effect size has the same direction.",
        "",
        "| Benchmark | First | Second | Paired n | Nonzero n | p-value | Holm p | Rank-biserial | Hedges gz | 95% CI (A−B) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    if payload["pairwise"]:
        for item in payload["pairwise"]:
            def fmt(value):
                return "—" if value is None else f"{value:.5g}"
            ci = item.get("mean_difference_ci", {})
            ci_text = f"[{fmt(ci.get('lower'))}, {fmt(ci.get('upper'))}]"
            lines.append(
                f"| {item['benchmark']} | {item['algorithm_a']} | {item['algorithm_b']} | "
                f"{item['n']} | {item.get('n_nonzero', item['n'])} | {fmt(item['p_value'])} | "
                f"{fmt(item['p_value_holm'])} | {fmt(item['rank_biserial'])} | "
                f"{fmt(item.get('hedges_gz'))} | {ci_text} |"
            )
    else:
        lines.append("| No eligible paired comparisons | — | — | — | — | — | — | — | — | — |")

    if payload.get("study_type") == "pso_component_ablation":
        design = payload.get("experiment_metadata", {})
        lines.extend([
            "",
            "## PSO component-ablation design",
            "",
            f"- Base configuration source: {design.get('source_profile_name', 'not recorded')}",
            f"- Base parameters: `{json.dumps(design.get('base_parameters', {}), sort_keys=True)}`",
            "",
            "| Variant | Removed component |",
            "|---|---|",
        ])
        for variant in design.get("variants", []):
            removed = ", ".join(variant.get("removed_components", [])) or "None (baseline)"
            lines.append(f"| {variant.get('name', variant.get('id', 'variant'))} | {removed} |")

    lines.extend([
        "",
        "## Population diversity",
        "",
        payload["diversity_definition"],
        "",
        "Random Search has no persistent population, so its population-diversity values are not applicable.",
        "",
        "## Interpretation cautions",
        "",
        "- These tests are run separately within each benchmark; they do not justify pooling heterogeneous objective scales.",
        "- Paired tests use only seeds present for both algorithms. Friedman uses seeds common to every algorithm in that benchmark.",
        "- Holm adjustment is applied to the pairwise Wilcoxon comparisons within each benchmark.",
        "- Friedman Kendall's W is reported as an omnibus effect size; Wilcoxon nonzero n excludes exact paired ties.",
        "- Statistical significance does not establish practical importance or algorithmic superiority beyond this protocol.",
        "- Population diversity measures spread in normalized decision space; it is not a measure of solution quality.",
        "- Inspect raw per-run data and the archived experiment configuration before making research claims.",
        "",
    ])
    for warning in payload["warnings"]:
        lines.append(f"- **Data limitation:** {warning}")
    return "\n".join(lines)


def analyze_experiment_directory(directory: str | Path) -> dict[str, Any]:
    """Build descriptive curves, paired tests and rank summaries from archived CSVs."""
    root = Path(directory).resolve()
    run_rows = _read_csv(root / "runs.csv")
    convergence_rows = _read_csv(root / "convergence.csv")
    if not run_rows:
        raise ValueError("The experiment contains no run-level observations")

    config_path = root / "experiment_config.json"
    if not config_path.is_file():
        raise ValueError("experiment_config.json is missing")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    experiment_name = root.name

    algorithm_names: dict[str, str] = {}
    observed_dimensions = sorted({
        int(float(row.get("dimension") or config.get("dimension", 0)))
        for row in run_rows
    })
    multi_dimension = len(observed_dimensions) > 1
    benchmark_names = set()
    benchmark_dimensions: dict[str, int] = {}
    grouped_runs: dict[tuple[str, str], list[dict[str, Any]]] = {}
    by_benchmark_algorithm_seed: dict[tuple[str, str], dict[int, float]] = {}

    for row in run_rows:
        algorithm_id = _algorithm_key(row)
        algorithm_names[algorithm_id] = row.get("algorithm") or algorithm_id
        function_name = row.get("function") or "unknown"
        dimension_value = int(float(row.get("dimension") or config.get("dimension", 0)))
        benchmark = f"{function_name} (D={dimension_value})" if multi_dimension else function_name
        benchmark_names.add(benchmark)
        benchmark_dimensions[benchmark] = dimension_value
        key = (benchmark, algorithm_id)
        grouped_runs.setdefault(key, []).append(row)
        seed = int(float(row.get("seed", row.get("run", "0"))))
        by_benchmark_algorithm_seed.setdefault(key, {})[seed] = float(_number(row, "best_fitness"))

    summary: list[dict[str, Any]] = []
    benchmark_rank_rows: list[dict[str, Any]] = []
    rank_values: dict[str, list[float]] = {key: [] for key in algorithm_names}

    for benchmark in sorted(benchmark_names):
        current = []
        for (function, algorithm_id), rows in grouped_runs.items():
            if function != benchmark:
                continue
            values = [float(_number(row, "best_fitness")) for row in rows]
            errors = [float(_number(row, "absolute_error", optional=True) or 0.0) for row in rows]
            success = [int(float(row.get("success", "0") or 0)) for row in rows]
            runtimes = [float(_number(row, "runtime_seconds")) for row in rows]
            current.append({
                "algorithm_id": algorithm_id,
                "algorithm": algorithm_names[algorithm_id],
                "benchmark": benchmark,
                "dimension": benchmark_dimensions[benchmark],
                "runs": len(values),
                "best_fitness": min(values),
                "worst_fitness": max(values),
                "mean_fitness": mean(values),
                "median_fitness": median(values),
                "std_fitness": stdev(values) if len(values) > 1 else 0.0,
                "mean_ci": bootstrap_mean_ci(
                    values,
                    seed=int(config.get("base_seed", 2026)) + sum(
                        ord(char) for char in f"{benchmark}:{algorithm_id}"
                    ),
                ),
                "mean_absolute_error": mean(errors),
                "success_count": sum(success),
                "success_rate": mean(success),
                "mean_runtime_seconds": mean(runtimes),
            })
        ranks = rankdata([item["mean_fitness"] for item in current], method="average")
        for item, rank in zip(current, ranks, strict=True):
            item["benchmark_rank"] = float(rank)
            rank_values[item["algorithm_id"]].append(float(rank))
            benchmark_rank_rows.append({
                "benchmark": benchmark,
                "dimension": benchmark_dimensions[benchmark],
                "algorithm_id": item["algorithm_id"],
                "algorithm": item["algorithm"],
                "mean_fitness": item["mean_fitness"],
                "rank": float(rank),
            })
            summary.append(item)

    overall_ranking = []
    for algorithm_id, values in rank_values.items():
        if values:
            overall_ranking.append({
                "algorithm_id": algorithm_id,
                "algorithm": algorithm_names[algorithm_id],
                "average_rank": mean(values),
                "benchmarks_ranked": len(values),
            })
    overall_ranking.sort(key=lambda item: (item["average_rank"], item["algorithm"]))
    for index, item in enumerate(overall_ranking, start=1):
        item["rank"] = index

    friedman_rows: list[dict[str, Any]] = []
    pairwise_rows: list[dict[str, Any]] = []
    for benchmark in sorted(benchmark_names):
        algorithms = sorted(
            algorithm_id for (function, algorithm_id) in grouped_runs if function == benchmark
        )
        if len(algorithms) >= 3:
            seed_sets = [
                set(by_benchmark_algorithm_seed.get((benchmark, algorithm_id), {}))
                for algorithm_id in algorithms
            ]
            common_seeds = sorted(set.intersection(*seed_sets)) if seed_sets else []
            if len(common_seeds) >= 2:
                samples = [
                    [
                        by_benchmark_algorithm_seed[(benchmark, algorithm_id)][seed]
                        for seed in common_seeds
                    ]
                    for algorithm_id in algorithms
                ]
                test = _safe_stat(friedman_test, *samples)
                friedman_rows.append({
                    "benchmark": benchmark,
                    "algorithms": [algorithm_names[item] for item in algorithms],
                    "n_treatments": len(algorithms),
                    "n_blocks": len(common_seeds),
                    "statistic": test.get("statistic") if test else None,
                    "degrees_of_freedom": test.get("degrees_of_freedom") if test else None,
                    "kendall_w": test.get("kendall_w") if test else None,
                    "p_value": test.get("p_value") if test else None,
                    "note": None if test else "Friedman statistic was undefined for these data.",
                })
            else:
                friedman_rows.append({
                    "benchmark": benchmark,
                    "algorithms": [algorithm_names[item] for item in algorithms],
                    "n_treatments": len(algorithms),
                    "n_blocks": len(common_seeds),
                    "statistic": None,
                    "degrees_of_freedom": len(algorithms) - 1,
                    "kendall_w": None,
                    "p_value": None,
                    "note": "At least two common paired seeds are required.",
                })

        current_pairwise = []
        for algorithm_a, algorithm_b in combinations(algorithms, 2):
            values_a = by_benchmark_algorithm_seed.get((benchmark, algorithm_a), {})
            values_b = by_benchmark_algorithm_seed.get((benchmark, algorithm_b), {})
            common_seeds = sorted(set(values_a) & set(values_b))
            if len(common_seeds) < 2:
                continue
            sample_a = [values_a[seed] for seed in common_seeds]
            sample_b = [values_b[seed] for seed in common_seeds]
            test = _safe_stat(wilcoxon_paired, sample_a, sample_b)
            effect = paired_effect_size(
                sample_a, sample_b,
                seed=int(config.get("base_seed", 2026)) + len(current_pairwise),
            )
            current_pairwise.append({
                "benchmark": benchmark,
                "algorithm_a_id": algorithm_a,
                "algorithm_a": algorithm_names[algorithm_a],
                "algorithm_b_id": algorithm_b,
                "algorithm_b": algorithm_names[algorithm_b],
                "n": len(common_seeds),
                "n_nonzero": test.get("n_nonzero") if test else None,
                "n_zero": test.get("n_zero") if test else None,
                "mean_difference_a_minus_b": mean(a - b for a, b in zip(sample_a, sample_b, strict=True)),
                "median_difference_a_minus_b": median(a - b for a, b in zip(sample_a, sample_b, strict=True)),
                "statistic": test.get("statistic") if test else None,
                "p_value": test.get("p_value") if test else None,
                "p_value_holm": None,
                "rank_biserial": test.get("rank_biserial") if test else None,
                "cohen_dz": effect["cohen_dz"],
                "hedges_gz": effect["hedges_gz"],
                "mean_difference_ci": effect["mean_difference_ci"],
            })
        eligible = [
            (index, row["p_value"])
            for index, row in enumerate(current_pairwise)
            if row["p_value"] is not None
        ]
        if eligible:
            adjusted = holm_adjust([float(value) for _, value in eligible])
            for (index, _), adjusted_value in zip(eligible, adjusted, strict=True):
                current_pairwise[index]["p_value_holm"] = float(adjusted_value)
        pairwise_rows.extend(current_pairwise)

    # Align run-level convergence traces on a common NFE grid before summarizing.
    grouped_traces: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for row in convergence_rows:
        algorithm_id = _algorithm_key(row)
        function_name = row.get("function") or "unknown"
        dimension_value = int(float(row.get("dimension") or config.get("dimension", 0)))
        benchmark = f"{function_name} (D={dimension_value})" if multi_dimension else function_name
        run_id = row.get("seed") or row.get("run") or "0"
        grouped_traces.setdefault((benchmark, algorithm_id, run_id), []).append(row)

    observed_max_evals = max(
        (int(float(row.get("nfe", 1))) for row in convergence_rows),
        default=1,
    )
    max_evals = int(config.get("max_evals") or observed_max_evals)
    grid = np.unique(
        np.rint(np.linspace(1, max_evals, min(41, max_evals))).astype(int)
    )
    grouped_curves: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for (benchmark, algorithm_id, run_id), rows in grouped_traces.items():
        ordered = sorted(rows, key=lambda row: int(float(row["nfe"])))
        x = np.asarray([float(row["nfe"]) for row in ordered], dtype=float)
        y = np.asarray([float(row["best_so_far"]) for row in ordered], dtype=float)
        unique_x, unique_indices = np.unique(x, return_index=True)
        y = y[unique_indices]
        # Best-so-far is a step process: carry forward the last observed value,
        # rather than linearly interpolating between objective evaluations.
        best_indices = np.searchsorted(unique_x, grid, side="right") - 1
        best_indices = np.clip(best_indices, 0, len(y) - 1)
        best_values = y[best_indices]
        diversity_x = []
        diversity_y = []
        for row in ordered:
            value = _number(row, "population_diversity", optional=True)
            if value is not None:
                diversity_x.append(float(row["nfe"]))
                diversity_y.append(value)
        diversity_values = None
        if diversity_x:
            dx = np.asarray(diversity_x, dtype=float)
            dy = np.asarray(diversity_y, dtype=float)
            ux, ui = np.unique(dx, return_index=True)
            dy = dy[ui]
            diversity_values = (
                np.full_like(grid, dy[0], dtype=float)
                if len(ux) == 1 else np.interp(grid, ux, dy)
            )
        grouped_curves.setdefault((benchmark, algorithm_id), []).append({
            "best": best_values,
            "diversity": diversity_values,
        })

    curves: list[dict[str, Any]] = []
    for (benchmark, algorithm_id), runs_for_curve in sorted(grouped_curves.items()):
        best_matrix = np.vstack([item["best"] for item in runs_for_curve])
        diversity_runs = [
            item["diversity"] for item in runs_for_curve if item["diversity"] is not None
        ]
        diversity_matrix = np.vstack(diversity_runs) if diversity_runs else None
        points = []
        for index, nfe in enumerate(grid):
            best_at_nfe = best_matrix[:, index]
            diversity_at_nfe = (
                diversity_matrix[:, index] if diversity_matrix is not None else np.asarray([])
            )
            points.append({
                "nfe": int(round(float(nfe))),
                "mean_best": float(np.mean(best_at_nfe)),
                "median_best": float(np.median(best_at_nfe)),
                "q25_best": float(np.percentile(best_at_nfe, 25)),
                "q75_best": float(np.percentile(best_at_nfe, 75)),
                "mean_diversity": (
                    float(np.mean(diversity_at_nfe)) if diversity_at_nfe.size else None
                ),
                "q25_diversity": (
                    float(np.percentile(diversity_at_nfe, 25)) if diversity_at_nfe.size else None
                ),
                "q75_diversity": (
                    float(np.percentile(diversity_at_nfe, 75)) if diversity_at_nfe.size else None
                ),
                "diversity_runs": int(len(diversity_runs)),
            })
        curves.append({
            "benchmark": benchmark,
            "dimension": benchmark_dimensions.get(benchmark),
            "algorithm_id": algorithm_id,
            "algorithm": algorithm_names.get(algorithm_id, algorithm_id),
            "runs": len(runs_for_curve),
            "diversity_available": bool(diversity_runs),
            "points": points,
        })

    warnings = []
    if int(config.get("runs", 1)) < 2:
        warnings.append("The protocol has fewer than two independent runs; inferential tests are omitted.")
    if len(benchmark_names) < 2:
        warnings.append("Overall average rank is based on a single benchmark and should not be generalized.")
    if not pairwise_rows:
        warnings.append("No paired Wilcoxon comparisons met the minimum common-seed requirement.")
    if any(not item["diversity_available"] for item in curves):
        warnings.append("At least one method has no population-diversity trace; this is expected for non-population methods.")

    metadata = config.get("experiment_metadata", {}) or {}
    diversity_definition = (
        "At each recorded NFE, normalized population diversity is the mean Euclidean distance "
        "of population members from their centroid after scaling each decision coordinate to "
        "[0, 1], divided by sqrt(D). It is a bounded descriptive spread indicator (0 to 0.5)."
    )
    payload = {
        "experiment_name": experiment_name,
        "study_type": metadata.get("study_type", "standard"),
        "protocol": {
            "algorithm_count": len(algorithm_names),
            "benchmark_count": len(benchmark_names),
            "runs": int(config.get("runs", 0)),
            "dimension": int(config.get("dimension", 0)),
            "dimensions": observed_dimensions or list(config.get("dimensions", [config.get("dimension", 0)])),
            "max_evals": max_evals,
            "seed_policy": config.get("seed_policy", "paired seed sequence"),
        },
        "algorithms": [
            {"id": key, "name": value} for key, value in sorted(algorithm_names.items())
        ],
        "benchmarks": sorted(benchmark_names),
        "summary": summary,
        "benchmark_ranks": benchmark_rank_rows,
        "overall_ranking": overall_ranking,
        "friedman": friedman_rows,
        "pairwise": pairwise_rows,
        "curves": curves,
        "diversity_definition": diversity_definition,
        "experiment_metadata": metadata,
        "warnings": warnings,
    }

    (root / "analytics.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    (root / "analysis_report.md").write_text(_build_report(payload), encoding="utf-8")

    # Refresh only manifests that already exist. This preserves legacy v0.6
    # folders as explicitly untracked instead of retroactively claiming origin.
    provenance_path = root / "provenance.json"
    if provenance_path.is_file():
        from metaheuristic_lab.provenance import write_manifest

        previous = json.loads(provenance_path.read_text(encoding="utf-8"))
        write_manifest(
            root,
            artifact_type=previous.get("artifact", {}).get("type", "experiment_result"),
            project_metadata=previous.get("project", {}),
            context=previous.get("context", {}),
        )
    return payload
