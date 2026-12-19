# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PYSOA-CEC-AUDIT-0160

"""Provider integration audit for the two CEC suites used by the PySOA paper."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from metaheuristic_lab.benchmarks.opfunu_provider import cec_provider_info
from metaheuristic_lab.benchmarks.pysoa_cec import (
    CEC2017_PYSOA_DIMENSIONS,
    load_pysoa_cec2017,
    load_pysoa_cec2019_official,
)


def _audit_problem(problem, *, probes: int, seed: int) -> dict[str, Any]:
    lower, upper = problem.bounds()
    metadata = dict(problem.metadata)
    rng = np.random.default_rng(seed)
    points = rng.uniform(lower, upper, size=(probes, problem.dimension))
    values: list[float] = []
    errors: list[str] = []
    for point in points:
        try:
            values.append(float(problem.evaluate(point)))
        except Exception as exc:  # provider-specific errors belong in the audit record
            errors.append(f"{type(exc).__name__}: {exc}")

    repeatability = False
    try:
        first = float(problem.evaluate(points[0]))
        second = float(problem.evaluate(points[0]))
        repeatability = bool(np.isclose(first, second, rtol=0.0, atol=0.0))
    except Exception as exc:
        errors.append(f"repeatability: {type(exc).__name__}: {exc}")

    optimum_vector = metadata.get("optimum_vector")
    reference_match: bool | None = None
    if optimum_vector is not None:
        try:
            value = float(problem.evaluate(np.asarray(optimum_vector, dtype=float)))
            reference_match = bool(np.isclose(value, problem.optimum, rtol=1e-6, atol=1e-7))
        except Exception as exc:
            errors.append(f"reference vector: {type(exc).__name__}: {exc}")
            reference_match = False

    bounds_valid = bool(
        np.all(np.isfinite(lower)) and np.all(np.isfinite(upper)) and np.all(lower < upper)
    )
    finite_probes = len(values) == probes and all(np.isfinite(value) for value in values)
    passed = bounds_valid and finite_probes and repeatability and reference_match is not False
    complete = passed and reference_match is True
    return {
        "name": problem.name,
        "suite": metadata.get("suite"),
        "function_id": metadata.get("function_id"),
        "dimension": int(problem.dimension),
        "dimension_fixed": bool(metadata.get("dimension_fixed", False)),
        "bounds": [float(lower[0]), float(upper[0])],
        "bounds_valid": bounds_valid,
        "finite_probe_count": len(values),
        "requested_probe_count": probes,
        "deterministic_repeatability": repeatability,
        "reference_vector_available": optimum_vector is not None,
        "reference_vector_matches_f_global": reference_match,
        "reference_optimum": float(problem.optimum),
        "status": "passed" if complete else "partial" if passed else "failed",
        "validation_level": metadata.get("validation_level", "provider adapter integration only"),
        "errors": errors,
    }


def run_pysoa_cec_audit(*, probes: int = 5, seed: int = 2026) -> dict[str, Any]:
    if probes < 1:
        raise ValueError("probes must be >= 1")
    provider = cec_provider_info()
    records: list[dict[str, Any]] = []
    suite_reports: list[dict[str, Any]] = []

    for dimension in CEC2017_PYSOA_DIMENSIONS:
        problems, report = load_pysoa_cec2017(dimension)
        suite_reports.append({"suite": "CEC 2017", "dimension": dimension, **report})
        for index, (name, problem) in enumerate(sorted(problems.items())):
            records.append(_audit_problem(
                problem, probes=probes, seed=seed + dimension * 1000 + index
            ))

    cec2019, report2019 = load_pysoa_cec2019_official()
    suite_reports.append({"suite": "CEC 2019 official 100-Digit Challenge", **report2019})
    for index, (name, problem) in enumerate(sorted(cec2019.items())):
        records.append(_audit_problem(problem, probes=probes, seed=seed + 201900 + index))

    expected_count = 29 * len(CEC2017_PYSOA_DIMENSIONS) + 10
    passed = sum(item["status"] == "passed" for item in records)
    partial = sum(item["status"] == "partial" for item in records)
    failed = sum(item["status"] == "failed" for item in records)
    if not provider["available"]:
        status = "provider_missing"
    elif failed:
        status = "failed"
    elif len(records) == expected_count and partial == 0:
        status = "passed"
    elif records:
        status = "partial"
    else:
        status = "no_compatible_functions"

    return {
        "schema_version": "1.0",
        "audit": "MORP PySOA CEC provider integration audit",
        "status": status,
        "provider": provider,
        "protocol": {
            "cec2017_dimensions": list(CEC2017_PYSOA_DIMENSIONS),
            "cec2017_functions_per_dimension": 29,
            "cec2019_protocol": "official-100-digit per-function dimensions and bounds",
            "cec2019_function_count": 10,
            "probes_per_function": probes,
            "seed": seed,
            "checks": [
                "provider loads all expected functions",
                "finite ordered bounds",
                "finite objective values on seeded uniform probes",
                "exact repeated evaluation at a fixed probe",
                "provider optimum vector reproduces provider f_global when available",
                "CEC 2019 per-function dimensions and bounds match the official protocol",
            ],
            "limitations": [
                "This is a provider integration audit, not an independent C/C++/MATLAB reference implementation parity test.",
                "A provider-supplied optimum vector is not an independent proof of global optimality.",
                "CEC 2017 and CEC 2019 track identity and protocol discrepancies remain documented in pysoa_cec_protocol.json.",
            ],
        },
        "summary": {
            "expected_function_instances": expected_count,
            "loaded_function_instances": len(records),
            "passed": passed,
            "partial": partial,
            "failed": failed,
            "missing": max(0, expected_count - len(records)),
        },
        "suites": suite_reports,
        "functions": records,
    }


def write_pysoa_cec_audit(report: dict[str, Any], output_dir: str | Path) -> tuple[Path, Path]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    json_path = destination / "pysoa_cec_audit.json"
    markdown_path = destination / "pysoa_cec_audit.md"
    json_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    lines = [
        f"# {report['audit']}",
        "",
        f"- Status: **{report['status']}**",
        f"- Provider: {report['provider']['distribution']} {report['provider']['version']}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
    ]
    for key, value in report["summary"].items():
        lines.append(f"| {key.replace('_', ' ').title()} | {value} |")
    lines.extend([
        "",
        "## Per-function checks",
        "",
        "| Function | D | Status | Bounds valid | Finite probes | Repeatable | Reference vector |",
        "|---|---:|---|---|---:|---|---|",
    ])
    for item in report["functions"]:
        lines.append(
            f"| {item['name']} | {item['dimension']} | {item['status']} | "
            f"{item['bounds_valid']} | {item['finite_probe_count']}/{item['requested_probe_count']} | "
            f"{item['deterministic_repeatability']} | {item['reference_vector_matches_f_global']} |"
        )
    lines.extend(["", "## Limitations", ""])
    lines.extend(f"- {item}" for item in report["protocol"]["limitations"])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, markdown_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit the PySOA CEC 2017/2019 provider integration.")
    parser.add_argument("--probes", type=int, default=5)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output-dir", default="artifacts/pysoa-cec-audit")
    args = parser.parse_args()
    report = run_pysoa_cec_audit(probes=args.probes, seed=args.seed)
    json_path, markdown_path = write_pysoa_cec_audit(report, args.output_dir)
    print(json.dumps({
        "status": report["status"],
        "summary": report["summary"],
        "json": str(json_path),
        "markdown": str(markdown_path),
    }, indent=2))
    return 0 if report["status"] == "passed" else 2 if report["status"] == "provider_missing" else 1


if __name__ == "__main__":
    raise SystemExit(main())
