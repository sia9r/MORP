# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-CEC-AUDIT-0130

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from metaheuristic_lab.benchmarks.opfunu_provider import (
    SUPPORTED_CEC_YEARS,
    cec_provider_info,
    load_opfunu_cec_benchmarks,
)


def run_cec_audit(
    *,
    dimension: int = 10,
    years: tuple[int, ...] = SUPPORTED_CEC_YEARS,
    probes: int = 5,
    seed: int = 2026,
) -> dict[str, Any]:
    """Run metadata, bounds, finite-evaluation and repeatability checks.

    This is an integration audit of the selected external provider. It does not
    independently reproduce the official CEC source code or prove global optima.
    """
    if dimension < 2:
        raise ValueError("dimension must be >= 2")
    if probes < 1:
        raise ValueError("probes must be >= 1")

    provider = cec_provider_info()
    problems, diagnostics = load_opfunu_cec_benchmarks(dimension, years)
    rng = np.random.default_rng(seed)
    records: list[dict[str, Any]] = []

    for index, (name, problem) in enumerate(sorted(problems.items())):
        lower, upper = problem.bounds()
        metadata = dict(problem.metadata)
        samples = rng.uniform(lower, upper, size=(probes, dimension))
        values: list[float] = []
        sample_errors: list[str] = []
        for sample in samples:
            try:
                values.append(problem.evaluate(sample))
            except Exception as exc:
                sample_errors.append(f"{type(exc).__name__}: {exc}")

        deterministic = False
        if len(samples):
            try:
                first = problem.evaluate(samples[0])
                second = problem.evaluate(samples[0])
                deterministic = bool(np.isclose(first, second, rtol=0.0, atol=0.0))
            except Exception as exc:
                sample_errors.append(f"repeatability: {type(exc).__name__}: {exc}")

        optimum_vector = metadata.get("optimum_vector")
        reference_match: bool | None = None
        if optimum_vector is not None:
            try:
                reference_value = problem.evaluate(optimum_vector)
                reference_match = bool(np.isclose(
                    reference_value, problem.optimum, rtol=1e-6, atol=1e-7
                ))
            except Exception as exc:
                sample_errors.append(f"reference vector: {type(exc).__name__}: {exc}")
                reference_match = False

        bounds_valid = bool(
            np.all(np.isfinite(lower)) and np.all(np.isfinite(upper))
            and np.all(lower < upper)
        )
        finite_samples = len(values) == probes and all(np.isfinite(value) for value in values)
        checks_passed = bounds_valid and finite_samples and deterministic and reference_match is not False
        reference_complete = reference_match is True
        status = "passed" if checks_passed and reference_complete else (
            "partial" if checks_passed else "failed"
        )
        records.append({
            "name": name,
            "suite": metadata.get("suite"),
            "function_id": metadata.get("function_id"),
            "status": status,
            "dimension": dimension,
            "bounds_valid": bounds_valid,
            "finite_probe_count": len(values),
            "requested_probe_count": probes,
            "deterministic_repeatability": deterministic,
            "reference_vector_available": optimum_vector is not None,
            "reference_vector_matches_f_global": reference_match,
            "reference_optimum": float(problem.optimum),
            "errors": sample_errors,
            "validation_level": metadata.get("validation_level"),
        })

    passed = sum(item["status"] == "passed" for item in records)
    partial = sum(item["status"] == "partial" for item in records)
    failed = sum(item["status"] == "failed" for item in records)
    suites_complete = bool(diagnostics) and all(
        item.get("status") == "available" and item.get("skipped_count", 0) == 0
        for item in diagnostics
    )
    provider_missing = not bool(provider["available"])
    if provider_missing:
        overall_status = "provider_missing"
    elif failed:
        overall_status = "failed"
    elif records and suites_complete and partial == 0:
        overall_status = "passed"
    elif records:
        overall_status = "partial"
    else:
        overall_status = "no_compatible_functions"

    return {
        "schema_version": "1.0",
        "audit": "MORP CEC provider integration audit",
        "status": overall_status,
        "protocol": {
            "dimension": dimension,
            "years": list(years),
            "probes_per_function": probes,
            "seed": seed,
            "checks": [
                "finite ordered bounds",
                "finite objective values on seeded uniform probes",
                "exact repeated evaluation at one fixed probe",
                "provider x_global evaluation against provider f_global when available",
            ],
            "limitations": [
                "does not independently reproduce official CEC implementations or data files",
                "does not prove global optimality",
                "does not certify every competition track or technical-report variant",
                "provider availability and dimension support can vary by CEC year",
            ],
        },
        "provider": provider,
        "summary": {
            "requested_year_count": len(years),
            "available_suite_count": sum(item.get("status") == "available" for item in diagnostics),
            "loaded_function_count": len(records),
            "passed_function_count": passed,
            "partial_function_count": partial,
            "failed_function_count": failed,
            "all_requested_suites_complete": suites_complete,
        },
        "suite_diagnostics": diagnostics,
        "functions": records,
    }


def write_cec_audit(report: dict[str, Any], output_dir: str | Path) -> tuple[Path, Path]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    json_path = destination / "cec_audit.json"
    markdown_path = destination / "cec_audit.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        f"# {report['audit']}",
        "",
        f"- Status: **{report['status']}**",
        f"- Provider: {report['provider']['distribution']} {report['provider']['version']}",
        f"- Dimension: {report['protocol']['dimension']}",
        f"- CEC years: {', '.join(map(str, report['protocol']['years']))}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
    ]
    for key, value in report["summary"].items():
        lines.append(f"| {key.replace('_', ' ').title()} | {value} |")
    lines.extend(["", "## Function checks", "", "| Function | Status | Reference vector | Finite probes |", "|---|---|---|---:|"])
    for item in report["functions"]:
        lines.append(
            f"| {item['name']} | {item['status']} | "
            f"{item['reference_vector_matches_f_global']} | "
            f"{item['finite_probe_count']}/{item['requested_probe_count']} |"
        )
    lines.extend(["", "## Limitations", ""])
    lines.extend(f"- {item}" for item in report["protocol"]["limitations"])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, markdown_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit the optional MORP CEC benchmark provider.")
    parser.add_argument("--dimension", type=int, default=10)
    parser.add_argument("--years", default="all", help="Comma-separated CEC years or 'all'.")
    parser.add_argument("--probes", type=int, default=5)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output-dir", default="artifacts/cec-audit")
    parser.add_argument(
        "--allow-partial", action="store_true",
        help="Return success for partial provider coverage while retaining the partial status in the report.",
    )
    args = parser.parse_args()
    years = SUPPORTED_CEC_YEARS if args.years.casefold() == "all" else tuple(
        int(item.strip()) for item in args.years.split(",") if item.strip()
    )
    report = run_cec_audit(
        dimension=args.dimension, years=years, probes=args.probes, seed=args.seed
    )
    json_path, markdown_path = write_cec_audit(report, args.output_dir)
    print(json.dumps({
        "status": report["status"],
        "summary": report["summary"],
        "json": str(json_path),
        "markdown": str(markdown_path),
    }, indent=2))
    if report["status"] == "provider_missing":
        raise SystemExit(2)
    if report["status"] == "partial" and args.allow_partial:
        return
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
