# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
"""CEC suite presets and protocol checks for the PySOA reproduction study.

CEC-2017 is the bound-constrained single-objective real-parameter suite.
CEC-2019 here means the official 100-Digit Challenge, whose first three
functions have fixed dimensions 9, 16 and 18 (not all dimension 10).
"""
from __future__ import annotations

from typing import Any
import numpy as np

from metaheuristic_lab.benchmarks.opfunu_provider import load_opfunu_cec_benchmarks

CEC2017_PYSOA_FUNCTION_IDS = (1, *range(3, 31))  # F2 was withdrawn; 29 functions remain.
CEC2017_PYSOA_DIMENSIONS = (10, 30, 50, 100)
CEC2017_PYSOA_BOUNDS = (-100.0, 100.0)
CEC2019_OFFICIAL_DIMENSIONS = {1: 9, 2: 16, 3: 18, **{i: 10 for i in range(4, 11)}}
CEC2019_OFFICIAL_BOUNDS = {
    1: (-8192.0, 8192.0), 2: (-16384.0, 16384.0), 3: (-4.0, 4.0),
    **{i: (-100.0, 100.0) for i in range(4, 11)},
}


def pysoa_cec_protocol_manifest() -> dict[str, Any]:
    """Return article-reported and technical-report protocols side by side."""
    return {
        "source_article": "Diab et al. (2026), PySOA, Cluster Computing 29:274, DOI 10.1007/s10586-026-05958-5",
        "cec2017": {
            "suite": "CEC 2017 bound-constrained single-objective real-parameter",
            "article_function_count": 29,
            "official_function_ids": list(CEC2017_PYSOA_FUNCTION_IDS),
            "dimensions": list(CEC2017_PYSOA_DIMENSIONS),
            "bounds": list(CEC2017_PYSOA_BOUNDS),
            "technical_report": "Awad et al., Problem Definitions and Evaluation Criteria for the CEC 2017 Special Session and Competition on Single Objective Bound Constrained Real-Parameter Numerical Optimization (2016/2017)",
            "article_reference_issue": "The PySOA bibliography reference [86] points to the constrained single-objective CEC-2017 track, not the bound-constrained 29-function track described in the experiments. The bound-constrained official report/repository is used for suite identity.",
            "f2_policy": "Exclude F2; the official 29-function suite uses F1 and F3-F30.",
        },
        "cec2019": {
            "suite": "CEC 2019 100-Digit Challenge",
            "official_function_count": 10,
            "official_dimensions": {str(k): v for k, v in CEC2019_OFFICIAL_DIMENSIONS.items()},
            "official_bounds": {str(k): list(v) for k, v in CEC2019_OFFICIAL_BOUNDS.items()},
            "official_optimum": 1.0,
            "technical_report": "Price, Awad, Ali and Suganthan, Problem Definitions and Evaluation Criteria for the 100-Digit Challenge Special Session and Competition on Single Objective Numerical Optimization (November 2018)",
            "article_reported_protocol": {
                "dimensions": {f"F{i:02d}": 10 for i in range(1, 11)},
                "bounds": {f"F{i:02d}": [-100.0, 100.0] for i in range(1, 11)},
                "reported_optimum": 1.0,
            },
            "critical_discrepancy": "The PySOA article's Table 3 reports D=10 and [-100,100] for all ten CEC-2019 functions. The official 100-Digit Challenge technical report specifies F1 D=9 / [-8192,8192], F2 D=16 / [-16384,16384], F3 D=18 / [-4,4], and F4-F10 D=10 / [-100,100]. Therefore the article-reported CEC-2019 protocol cannot be treated as official CEC-2019 for F1-F3.",
            "reproduction_policy": "Keep two clearly separated records: (a) article-reported settings, marked non-conformant for F1-F3; (b) official technical-report settings, used for standards-conformant CEC-2019 runs. Never silently substitute one for the other.",
        },
    }


def load_pysoa_cec2017(dimension: int):
    if dimension not in CEC2017_PYSOA_DIMENSIONS:
        raise ValueError(f"PySOA CEC-2017 reproduction dimensions must be one of {CEC2017_PYSOA_DIMENSIONS}")
    all_problems, diagnostics = load_opfunu_cec_benchmarks(dimension, years=(2017,))
    allowed = {f"CEC2017-F{i:02d}" for i in CEC2017_PYSOA_FUNCTION_IDS}
    selected = {name: problem for name, problem in all_problems.items() if name in allowed}
    unexpected = sorted(set(all_problems) - allowed - {"CEC2017-F02"})
    missing = sorted(allowed - set(selected))
    bounds_mismatch = []
    for name, problem in selected.items():
        lower, upper = problem.bounds()
        if not (np.allclose(lower, CEC2017_PYSOA_BOUNDS[0]) and np.allclose(upper, CEC2017_PYSOA_BOUNDS[1])):
            bounds_mismatch.append(name)
        problem.metadata.update({
            "study_suite": "PySOA CEC 2017",
            "study_protocol": "official bound-constrained CEC-2017; 29 functions; D in {10,30,50,100}",
            "official_function_id_policy": "F1,F3-F30; F2 withdrawn",
            "provider_bounds_match_official": name not in bounds_mismatch,
        })
    result = {
        "suite": "CEC 2017",
        "status": "not_installed" if not all_problems and diagnostics and diagnostics[0].get("status")=="not_installed" else (
            "available" if len(selected)==29 and not missing and not unexpected and not bounds_mismatch else "partial"
        ),
        "dimension": dimension,
        "expected_count": 29,
        "loaded_count": len(selected),
        "missing_function_ids": missing,
        "unexpected_function_ids": unexpected,
        "bounds_mismatch_function_ids": bounds_mismatch,
        "provider_diagnostics": diagnostics,
        "validation_level": "provider adapter checks only; official data parity still requires technical-report reference-vector tests",
    }
    return selected, result


def load_pysoa_cec2019_official():
    """Load official 100-Digit Challenge functions at their specified dimensions."""
    combined = {}
    per_function = []
    for function_id, dimension in CEC2019_OFFICIAL_DIMENSIONS.items():
        # CEC-2019 functions have different official dimensions. Ask the
        # provider to instantiate only this function; loading every class with
        # this function's dimension triggers missing matrix files (e.g. F10/D9).
        problems, diagnostics = load_opfunu_cec_benchmarks(
            dimension, years=(2019,), function_ids=(function_id,)
        )
        name = f"CEC2019-F{function_id:02d}"
        problem = problems.get(name)
        if problem is None:
            per_function.append({
                "function_id": function_id, "dimension": dimension,
                "status": "not_loaded", "diagnostics": diagnostics,
            })
            continue
        lower, upper = problem.bounds()
        expected_lower, expected_upper = CEC2019_OFFICIAL_BOUNDS[function_id]
        bounds_match = bool(
            np.allclose(lower, expected_lower, rtol=0.0, atol=1e-12)
            and np.allclose(upper, expected_upper, rtol=0.0, atol=1e-12)
        )
        problem.metadata.update({
            "study_suite": "PySOA CEC 2019 official 100-Digit Challenge",
            "study_protocol": "official technical-report per-function dimension and bounds",
            "official_dimension": dimension,
            "dimension_fixed": True,
            "official_bounds": [expected_lower, expected_upper],
            "provider_bounds_match_official": bounds_match,
        })
        combined[name] = problem
        per_function.append({
            "function_id": function_id, "dimension": dimension,
            "status": "available" if bounds_match else "bounds_mismatch",
            "provider_bounds": [float(lower[0]), float(upper[0])],
            "official_bounds": [expected_lower, expected_upper],
        })
    provider_missing = bool(per_function) and all(
        any(item.get("status") == "not_installed" for item in entry.get("diagnostics", []))
        for entry in per_function
    )
    overall = "not_installed" if provider_missing else (
        "available" if len(combined)==10 and all(x["status"]=="available" for x in per_function) else "partial"
    )
    return combined, {
        "suite": "CEC 2019",
        "suite_variant": "100-Digit Challenge",
        "status": overall,
        "expected_count": 10,
        "loaded_count": len(combined),
        "functions": per_function,
        "validation_level": "provider integration and official dimension/bounds comparison; reference C/MATLAB parity still required",
    }
