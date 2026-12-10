# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RELEASE-AUDIT-0120

from __future__ import annotations

import argparse
import inspect
import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.provenance import read_project_metadata, write_manifest


def _algorithm_kwargs(factory: Any, population_size: int) -> dict[str, Any]:
    parameters = inspect.signature(factory).parameters
    return {"population_size": population_size} if "population_size" in parameters else {}


def _audit_benchmark_optima(problems: dict[str, Any], tolerance: float) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for name, problem in problems.items():
        try:
            if "optimum_vector" not in problem.metadata:
                raise ValueError("metadata is missing optimum_vector")
            point = np.asarray(problem.metadata["optimum_vector"], dtype=float)
            if point.shape != (problem.dimension,):
                raise ValueError(
                    "optimum vector shape "
                    f"{point.shape} does not match dimension {problem.dimension}"
                )
            if not np.all(np.isfinite(point)):
                raise ValueError("optimum vector contains non-finite coordinates")
            lower, upper = problem.bounds()
            if np.any(point < lower) or np.any(point > upper):
                raise ValueError("declared optimum lies outside the search bounds")
            observed = problem.evaluate(point)
            if not math.isclose(
                observed, float(problem.optimum), rel_tol=tolerance, abs_tol=tolerance
            ):
                raise ValueError(
                    f"declared optimum mismatch: objective={observed:.12g}, "
                    f"metadata={float(problem.optimum):.12g}"
                )
            rows.append({
                "benchmark": name,
                "status": "passed",
                "dimension": problem.dimension,
                "declared_optimum": float(problem.optimum),
                "evaluated_optimum": observed,
            })
        except Exception as exc:
            rows.append({
                "benchmark": name,
                "status": "failed",
                "error": f"{type(exc).__name__}: {exc}",
            })
    return rows


def _audit_optimizer_matrix(
    algorithms: Any,
    problems: dict[str, Any],
    *,
    seed: int,
    max_evals: int,
    population_size: int,
    tolerance: float,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for algorithm_name in algorithms.names():
        factory = algorithms.factory(algorithm_name)
        kwargs = _algorithm_kwargs(factory, population_size)
        for benchmark_name, problem in problems.items():
            try:
                optimizer = algorithms.create(algorithm_name, **kwargs)
                result = optimizer.optimize(problem, seed=seed, max_evals=max_evals)
                lower, upper = problem.bounds()
                if result.nfe != max_evals:
                    raise ValueError(f"NFE mismatch: expected {max_evals}, received {result.nfe}")
                if result.algorithm != algorithm_name:
                    raise ValueError(
                        "algorithm identity mismatch: "
                        f"expected {algorithm_name}, got {result.algorithm}"
                    )
                if result.problem != benchmark_name:
                    raise ValueError(
                        "problem identity mismatch: "
                        f"expected {benchmark_name}, got {result.problem}"
                    )
                if result.seed != seed:
                    raise ValueError(f"seed mismatch: expected {seed}, received {result.seed}")
                if not math.isfinite(result.runtime_seconds) or result.runtime_seconds < 0:
                    raise ValueError("runtime_seconds must be finite and non-negative")
                if result.best_fitness < float(problem.optimum) - tolerance * max(
                    1.0, abs(float(problem.optimum))
                ):
                    raise ValueError("best fitness is below the declared global optimum")
                if result.best_position.shape != (problem.dimension,):
                    raise ValueError("best-position shape does not match problem dimension")
                if np.any(result.best_position < lower - tolerance) or np.any(
                    result.best_position > upper + tolerance
                ):
                    raise ValueError("best position violates problem bounds")
                recomputed = problem.evaluate(result.best_position)
                if not math.isclose(
                    recomputed, result.best_fitness, rel_tol=tolerance, abs_tol=tolerance
                ):
                    raise ValueError(
                        f"best fitness mismatch: result={result.best_fitness:.12g}, "
                        f"recomputed={recomputed:.12g}"
                    )
                trace = result.convergence
                if not trace:
                    raise ValueError("convergence trace is empty")
                trace_nfe = [int(item["nfe"]) for item in trace]
                trace_best = [float(item["best_so_far"]) for item in trace]
                if any(value < 1 or value > max_evals for value in trace_nfe):
                    raise ValueError("convergence trace contains out-of-budget NFE")
                if any(right < left for left, right in zip(trace_nfe, trace_nfe[1:])):
                    raise ValueError("convergence NFE is not monotonic")
                if trace_nfe[-1] != max_evals:
                    raise ValueError("convergence trace does not reach the full NFE budget")
                if any(not math.isfinite(value) for value in trace_best):
                    raise ValueError("convergence trace contains non-finite fitness")
                if any(right > left + tolerance for left, right in zip(trace_best, trace_best[1:])):
                    raise ValueError("best-so-far convergence is not monotonic")
                if not math.isclose(
                    trace_best[-1], result.best_fitness, rel_tol=tolerance, abs_tol=tolerance
                ):
                    raise ValueError("final convergence value differs from best fitness")
                rows.append({
                    "algorithm": algorithm_name,
                    "benchmark": benchmark_name,
                    "status": "passed",
                    "nfe": result.nfe,
                    "best_fitness": result.best_fitness,
                    "runtime_seconds": result.runtime_seconds,
                    "trace_points": len(trace),
                })
            except Exception as exc:
                rows.append({
                    "algorithm": algorithm_name,
                    "benchmark": benchmark_name,
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                })
    return rows


def _audit_determinism(
    algorithms: Any,
    problems: dict[str, Any],
    *,
    seed: int,
    max_evals: int,
    population_size: int,
    benchmark_names: tuple[str, ...],
    tolerance: float,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for algorithm_name in algorithms.names():
        factory = algorithms.factory(algorithm_name)
        kwargs = _algorithm_kwargs(factory, population_size)
        for benchmark_name in benchmark_names:
            problem = problems[benchmark_name]
            try:
                first = algorithms.create(algorithm_name, **kwargs).optimize(
                    problem, seed=seed, max_evals=max_evals
                )
                second = algorithms.create(algorithm_name, **kwargs).optimize(
                    problem, seed=seed, max_evals=max_evals
                )
                if first.nfe != second.nfe or first.nfe != max_evals:
                    raise ValueError("repeat runs returned different or incorrect NFE")
                if not np.array_equal(first.best_position, second.best_position):
                    raise ValueError("repeat runs returned different best positions")
                if not math.isclose(
                    first.best_fitness, second.best_fitness,
                    rel_tol=tolerance, abs_tol=tolerance,
                ):
                    raise ValueError("repeat runs returned different best fitness")
                first_trace = [item["best_so_far"] for item in first.convergence]
                second_trace = [item["best_so_far"] for item in second.convergence]
                if first_trace != second_trace:
                    raise ValueError("repeat runs returned different convergence traces")
                rows.append({
                    "algorithm": algorithm_name,
                    "benchmark": benchmark_name,
                    "status": "passed",
                    "seed": seed,
                })
            except Exception as exc:
                rows.append({
                    "algorithm": algorithm_name,
                    "benchmark": benchmark_name,
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                })
    return rows


def run_release_audit(
    *,
    dimension: int = 5,
    max_evals: int = 64,
    seed: int = 2026,
    population_size: int = 6,
    tolerance: float = 1e-9,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run deterministic benchmark, optimizer-contract and repeatability checks.

    This audit validates implementation contracts and declared benchmark optima.
    It does not rank algorithms or certify their scientific superiority.
    """
    if dimension < 2:
        raise ValueError("dimension must be >= 2")
    if max_evals < 8:
        raise ValueError("max_evals must be >= 8")
    if population_size < 2:
        raise ValueError("population_size must be >= 2")
    if seed < 0:
        raise ValueError("seed must be non-negative")
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")

    algorithms = get_algorithm_registry(discover_plugins=False)
    problems = get_benchmark_registry(dimension, discover_plugins=False)
    optimum_rows = _audit_benchmark_optima(problems, tolerance)
    optimizer_rows = _audit_optimizer_matrix(
        algorithms, problems,
        seed=seed, max_evals=max_evals, population_size=population_size, tolerance=tolerance,
    )
    deterministic_benchmarks = tuple(
        name for name in ("Sphere", "Rastrigin", "Rosenbrock") if name in problems
    )
    determinism_rows = _audit_determinism(
        algorithms, problems,
        seed=seed, max_evals=max_evals, population_size=population_size,
        benchmark_names=deterministic_benchmarks, tolerance=tolerance,
    )

    all_rows = optimum_rows + optimizer_rows + determinism_rows
    failures = sum(row["status"] != "passed" for row in all_rows)
    summary = {
        "benchmark_count": len(problems),
        "algorithm_count": len(algorithms.names()),
        "optimum_checks": len(optimum_rows),
        "optimizer_matrix_checks": len(optimizer_rows),
        "determinism_checks": len(determinism_rows),
        "total_checks": len(all_rows),
        "passed_checks": len(all_rows) - failures,
        "failed_checks": failures,
    }
    report: dict[str, Any] = {
        "schema_version": "1.0",
        "audit_type": "morp_release_implementation_contract",
        "status": "passed" if failures == 0 else "failed",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version.split()[0],
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "protocol": {
            "dimension": dimension,
            "max_evals_per_optimizer_case": max_evals,
            "seed": seed,
            "population_size": population_size,
            "tolerance": tolerance,
            "plugins_included": False,
        },
        "summary": summary,
        "benchmark_optima": optimum_rows,
        "optimizer_matrix": optimizer_rows,
        "determinism": determinism_rows,
        "scientific_scope_note": (
            "Passing verifies declared optimum metadata and implementation contracts "
            "under this finite smoke protocol. It does not establish convergence quality, "
            "statistical superiority, external benchmark certification or scientific validity."
        ),
    }
    if output_dir is not None:
        destination = Path(output_dir)
        destination.mkdir(parents=True, exist_ok=True)
        (destination / "release_audit.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        lines = [
            "<!-- SPDX-FileCopyrightText: 2026 sia9r",
            "SPDX-License-Identifier: Apache-2.0",
            "MORP-Project: MORP",
            "MORP-File-ID: MORP-FILE-CLASSICAL-AUDIT-REPORT-V020-0001 -->",
            "",
            "# MORP Release Audit",
            "",
            f"- Status: **{report['status'].upper()}**",
            f"- Generated: `{report['generated_at']}`",
            f"- Python: `{report['environment']['python']}`",
            f"- Platform: `{report['environment']['platform']}`",
            "",
            "## Protocol",
            "",
            f"- Dimension: {dimension}",
            f"- NFE per optimizer/benchmark case: {max_evals}",
            f"- Seed: {seed}",
            f"- Population size: {population_size}",
            f"- Plugins included: no",
            "",
            "## Summary",
            "",
            "| Measure | Count |",
            "|---|---:|",
        ]
        lines.extend(
            f"| {key.replace('_', ' ').title()} | {value} |"
            for key, value in summary.items()
        )
        lines += [
            "",
            "## Benchmark optimum checks",
            "",
            "| Benchmark | Status | Declared optimum | Evaluated optimum |",
            "|---|---|---:|---:|",
        ]
        for row in optimum_rows:
            lines.append(
                f"| {row['benchmark']} | {row['status']} | "
                f"{row.get('declared_optimum', '—')} | {row.get('evaluated_optimum', '—')} |"
            )
        lines += [
            "",
            "## Optimizer contract matrix",
            "",
            "| Algorithm | Benchmark | Status | NFE | Best fitness |",
            "|---|---|---|---:|---:|",
        ]
        for row in optimizer_rows:
            lines.append(
                f"| {row['algorithm']} | {row['benchmark']} | {row['status']} | "
                f"{row.get('nfe', '—')} | {row.get('best_fitness', '—')} |"
            )
        lines += [
            "",
            "## Determinism checks",
            "",
            f"{len(determinism_rows)} repeated-run checks across {len(deterministic_benchmarks)} "
            "representative benchmarks.",
            "",
            "## Scope and limitations",
            "",
            report["scientific_scope_note"],
            "",
        ]
        (destination / "release_audit.md").write_text("\n".join(lines), encoding="utf-8")
        project_root = Path(__file__).resolve().parents[3]
        manifest = write_manifest(
            destination,
            artifact_type="release_validation_audit",
            project_metadata=read_project_metadata(project_root),
            context={
                "status": report["status"],
                "summary": summary,
                "protocol": report["protocol"],
            },
        )
        report["artifact_manifest"] = manifest.get("artifact", {})
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the MORP release implementation-contract audit."
    )
    parser.add_argument("--dimension", type=int, default=5)
    parser.add_argument("--max-evals", type=int, default=64)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--population-size", type=int, default=6)
    parser.add_argument("--tolerance", type=float, default=1e-9)
    parser.add_argument("--output-dir", type=Path, default=Path("release_audit"))
    args = parser.parse_args()
    report = run_release_audit(
        dimension=args.dimension,
        max_evals=args.max_evals,
        seed=args.seed,
        population_size=args.population_size,
        tolerance=args.tolerance,
        output_dir=args.output_dir,
    )
    print(json.dumps({"status": report["status"], "summary": report["summary"],
                      "output_dir": str(args.output_dir)}, indent=2))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
