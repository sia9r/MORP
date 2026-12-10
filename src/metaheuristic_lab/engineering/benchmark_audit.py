# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-AUDIT-0140

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from metaheuristic_lab.engineering.registry import get_engineering_registry
from metaheuristic_lab.provenance import read_project_metadata, write_manifest


def run_engineering_catalog_audit(*, tolerance: float = 1e-7) -> dict[str, Any]:
    """Audit every built-in engineering model's evaluation contract and reference probes.

    This checks executable behavior and declared reference points. It does not
    certify that a literature formulation is the only valid variant or prove
    global optimality unless a separate exhaustive/analytical proof is documented.
    """
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")

    registry = get_engineering_registry(discover_plugins=False)
    problems = registry.list()
    records: list[dict[str, Any]] = []
    check_count = passed_count = failed_count = 0

    for problem in problems:
        checks: list[dict[str, Any]] = []
        midpoint = {
            variable.name: variable.repair((variable.lower + variable.upper) / 2.0)
            for variable in problem.variables
        }
        try:
            first = problem.evaluate(midpoint)
            second = problem.evaluate(midpoint)
            deterministic = (
                first.objective == second.objective
                and first.constraint_values == second.constraint_values
                and first.objectives == second.objectives
            )
            checks.extend([
                {
                    "name": "midpoint_evaluation",
                    "status": "passed",
                    "objective_finite": math.isfinite(first.objective),
                    "constraint_count": len(first.constraint_values),
                },
                {
                    "name": "deterministic_repeat",
                    "status": "passed" if deterministic else "failed",
                },
            ])
            if not deterministic:
                raise ValueError("repeated midpoint evaluation changed its result")
        except Exception as exc:
            checks.append({
                "name": "midpoint_evaluation",
                "status": "failed",
                "error": f"{type(exc).__name__}: {exc}",
            })

        reference_design = None
        reference_kind = None
        reference_expected = None
        if problem.reference_best_design is not None:
            reference_design = dict(problem.reference_best_design)
            reference_kind = "best_known_feasible"
            reference_expected = problem.reference_best_objective
        elif problem.reference_feasible_design is not None:
            reference_design = dict(problem.reference_feasible_design)
            reference_kind = "feasible_regression_point"

        if reference_design is not None:
            try:
                result = problem.evaluate(reference_design)
                feasible = bool(result.feasible)
                checks.append({
                    "name": "reference_design_feasibility",
                    "status": "passed" if feasible else "failed",
                    "kind": reference_kind,
                    "objective": result.objective,
                    "total_violation": result.total_violation,
                })
                if not feasible:
                    raise ValueError(
                        f"declared {reference_kind} is infeasible; "
                        f"violation={result.total_violation}"
                    )
                if reference_expected is not None:
                    matches = math.isclose(
                        result.objective, float(reference_expected),
                        rel_tol=tolerance, abs_tol=tolerance,
                    )
                    checks.append({
                        "name": "reference_objective_match",
                        "status": "passed" if matches else "failed",
                        "expected": float(reference_expected),
                        "actual": result.objective,
                        "tolerance": tolerance,
                    })
                    if not matches:
                        raise ValueError(
                            f"reference objective mismatch: expected {reference_expected}, "
                            f"received {result.objective}"
                        )
            except Exception as exc:
                checks.append({
                    "name": "reference_design_validation",
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                })

        local_passed = sum(item["status"] == "passed" for item in checks)
        local_failed = sum(item["status"] == "failed" for item in checks)
        check_count += len(checks)
        passed_count += local_passed
        failed_count += local_failed
        records.append({
            "id": problem.id,
            "name": problem.name,
            "category": problem.category,
            "variable_count": len(problem.variables),
            "constraint_count": len(problem.constraints),
            "objective_labels": list(
                problem.objective_labels or (problem.objective_name,)
            ),
            "reference_kind": reference_kind,
            "status": "passed" if local_failed == 0 else "failed",
            "checks": checks,
        })

    return {
        "schema_version": "1.0",
        "audit": "MORP Engineering Catalog Audit",
        "status": "passed" if failed_count == 0 and records else "failed",
        "protocol": {
            "builtin_only": True,
            "tolerance": tolerance,
            "checks": [
                "finite objective and constraint evaluation at repaired midpoint",
                "deterministic repeated midpoint evaluation",
                "feasibility of declared reference designs",
                "objective agreement for declared best-known reference designs",
            ],
            "limitations": [
                "does not prove global optimality for heuristic or literature reference points",
                "does not certify every published variant, code standard or real-world operating condition",
                "does not audit third-party engineering plugins",
                "does not replace structural, electrical, thermal or process safety review",
            ],
        },
        "summary": {
            "problem_count": len(records),
            "passed_problem_count": sum(item["status"] == "passed" for item in records),
            "failed_problem_count": sum(item["status"] == "failed" for item in records),
            "check_count": check_count,
            "passed_checks": passed_count,
            "failed_checks": failed_count,
            "reference_design_count": sum(
                item["reference_kind"] is not None for item in records
            ),
        },
        "problems": records,
    }


def write_engineering_audit(
    report: dict[str, Any], output_dir: str | Path
) -> tuple[Path, Path, Path]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    json_path = destination / "engineering_audit.json"
    markdown_path = destination / "engineering_audit.md"
    manifest_path = destination / "provenance.json"

    json_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        "<!-- SPDX-FileCopyrightText: 2026 sia9r",
        "SPDX-License-Identifier: Apache-2.0",
        "MORP-Project: MORP",
        "MORP-File-ID: MORP-FILE-ENGINEERING-AUDIT-REPORT-V020-0001 -->",
        "",
        f"# {report['audit']}",
        "",
        f"- Status: **{report['status']}**",
        f"- Built-in engineering problems: **{report['summary']['problem_count']}**",
        f"- Checks: **{report['summary']['passed_checks']} passed / "
        f"{report['summary']['failed_checks']} failed**",
        "",
        "## Problem results",
        "",
        "| Problem | Category | Variables | Constraints | Reference | Status |",
        "|---|---|---:|---:|---|---|",
    ]
    for item in report["problems"]:
        lines.append(
            f"| {item['name']} | {item['category']} | {item['variable_count']} | "
            f"{item['constraint_count']} | {item['reference_kind'] or 'not declared'} | "
            f"{item['status']} |"
        )
    lines.extend(["", "## Check details", ""])
    for item in report["problems"]:
        lines.extend([f"### {item['name']}", ""])
        for check in item["checks"]:
            lines.append(
                f"- **{check['name']}**: {check['status']}"
                + (
                    f" — {check.get('error')}"
                    if check.get("error") else ""
                )
            )
        lines.append("")
    lines.extend(["## Limitations", ""])
    lines.extend(f"- {item}" for item in report["protocol"]["limitations"])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    project_root = Path(__file__).resolve().parents[3]
    write_manifest(
        destination,
        artifact_type="engineering_catalog_audit",
        output_path=manifest_path,
        project_metadata=read_project_metadata(project_root),
        context={
            "status": report["status"],
            "summary": report["summary"],
            "protocol": report["protocol"],
        },
    )
    return json_path, markdown_path, manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit the built-in MORP engineering problem catalog."
    )
    parser.add_argument("--tolerance", type=float, default=1e-7)
    parser.add_argument("--output-dir", default="artifacts/engineering-audit")
    args = parser.parse_args()
    report = run_engineering_catalog_audit(tolerance=args.tolerance)
    json_path, markdown_path, manifest_path = write_engineering_audit(
        report, args.output_dir
    )
    print(json.dumps({
        "status": report["status"],
        "summary": report["summary"],
        "json": str(json_path),
        "markdown": str(markdown_path),
        "provenance": str(manifest_path),
    }, indent=2))
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
