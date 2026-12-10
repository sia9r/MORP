# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-128932982A9B22D5

from __future__ import annotations

import importlib
import re
from typing import Any

import numpy as np

from metaheuristic_lab.core.problem import ContinuousProblem

SUPPORTED_CEC_YEARS = (2005, 2014, 2017, 2019, 2020, 2022)


def opfunu_available() -> bool:
    try:
        importlib.import_module("opfunu")
        return True
    except ImportError:
        return False


def _as_vector(value: Any, dimension: int) -> np.ndarray | None:
    if value is None:
        return None
    array = np.asarray(value, dtype=float)
    if array.ndim == 2:
        if array.shape[0] < 1:
            return None
        array = array[0]
    if array.shape != (dimension,) or not np.all(np.isfinite(array)):
        return None
    return array.copy()


def _landscape(instance: Any) -> str:
    if bool(getattr(instance, "unimodal", False)):
        return "Unimodal"
    if bool(getattr(instance, "modality", False)):
        return "Multimodal"
    return "CEC composition / hybrid landscape"


def load_opfunu_cec_benchmarks(
    dimension: int,
    years: tuple[int, ...] = SUPPORTED_CEC_YEARS,
) -> tuple[dict[str, ContinuousProblem], list[dict[str, Any]]]:
    """Adapt externally installed OPFUNU CEC classes to MORP ContinuousProblem.

    OPFUNU is not bundled or installed by MORP. The adapter only uses its public
    class-discovery and benchmark-object interfaces when the user has installed it.
    """
    try:
        opfunu = importlib.import_module("opfunu")
    except ImportError:
        return {}, [{
            "suite": f"CEC {year}",
            "status": "not_installed",
            "message": "Optional provider OPFUNU is not installed.",
        } for year in years]

    problems: dict[str, ContinuousProblem] = {}
    diagnostics: list[dict[str, Any]] = []
    discover = getattr(opfunu, "get_functions_based_classname", None)
    if not callable(discover):
        return {}, [{
            "suite": "OPFUNU",
            "status": "incompatible",
            "message": "Installed package does not expose get_functions_based_classname().",
        }]

    for year in years:
        suite_name = f"CEC {year}"
        try:
            classes = discover(str(year))
        except Exception as exc:
            diagnostics.append({
                "suite": suite_name,
                "status": "error",
                "function_count": 0,
                "message": f"{type(exc).__name__}: {exc}",
            })
            continue

        loaded = 0
        skipped = 0
        for benchmark_class in classes or []:
            class_name = getattr(benchmark_class, "__name__", str(benchmark_class))
            function_token = class_name[:-4] if class_name.endswith(str(year)) else class_name
            match = re.search(r"F(\d+)$", function_token)
            if not match:
                skipped += 1
                continue
            try:
                instance = benchmark_class(ndim=dimension)
                lower = np.asarray(instance.lb, dtype=float)
                upper = np.asarray(instance.ub, dtype=float)
                lower = np.broadcast_to(lower, (dimension,)).copy()
                upper = np.broadcast_to(upper, (dimension,)).copy()
                if (
                    not np.all(np.isfinite(lower))
                    or not np.all(np.isfinite(upper))
                    or np.any(lower >= upper)
                ):
                    raise ValueError("provider returned invalid search bounds")

                optimum = float(instance.f_global)
                if not np.isfinite(optimum):
                    raise ValueError("provider returned a non-finite reference optimum")
                optimum_vector = _as_vector(getattr(instance, "x_global", None), dimension)
                has_valid_optimum_vector = optimum_vector is not None
                if optimum_vector is None:
                    optimum_vector = (lower + upper) / 2.0
                    optimum_note = "The provider did not expose a compatible x_global vector; plots fix other coordinates at the bounds midpoint."
                    optimum_position = "Reference vector unavailable from provider"
                else:
                    optimum_note = "Remaining plot coordinates are fixed at the first provider-supplied global-optimum vector."
                    optimum_position = "Provider-supplied global optimum vector"
                    evaluated_reference = float(instance.evaluate(optimum_vector))
                    if not np.isfinite(evaluated_reference) or not np.isclose(
                        evaluated_reference, optimum, rtol=1e-6, atol=1e-7
                    ):
                        raise ValueError(
                            "provider x_global evaluation does not match its declared f_global"
                        )

                center = float(np.mean(optimum_vector[:2]))
                radius = min(10.0, 0.1 * float(np.min(upper[:2] - lower[:2])))
                plot_lower = max(float(np.max(lower[:2] - radius)), center - radius)
                plot_upper = min(float(np.min(upper[:2] + radius)), center + radius)
                if not plot_lower < plot_upper:
                    plot_lower = float(np.max(lower[:2]))
                    plot_upper = float(np.min(upper[:2]))

                function_id = int(match.group(1))
                name = f"CEC{year}-F{function_id:02d}"
                if name in problems:
                    raise ValueError(f"duplicate provider function identifier: {name}")

                formula = str(getattr(instance, "latex_formula", "CEC benchmark function; see suite technical report."))
                metadata = {
                    "suite": suite_name,
                    "provider": "OPFUNU",
                    "provider_version": str(getattr(opfunu, "__version__", "unknown")),
                    "provider_license": "GPL-3.0 (third-party package; not bundled by MORP)",
                    "equation": formula,
                    "description": str(getattr(instance, "name", name)),
                    "landscape": _landscape(instance),
                    "separability": "Separable" if bool(getattr(instance, "separable", False)) else "Non-separable / mixed",
                    "convexity": "Convex" if bool(getattr(instance, "convex", False)) else "Non-convex / not declared convex",
                    "smoothness": "Differentiable" if bool(getattr(instance, "differentiable", False)) else "Not differentiable everywhere / not declared",
                    "optimum_position": optimum_position,
                    "optimum_coordinate": float(np.mean(optimum_vector)),
                    "optimum_vector": optimum_vector.tolist(),
                    "visualization_bounds": [plot_lower, plot_upper],
                    "plot_note": optimum_note,
                    "reference_optimum_source": "OPFUNU benchmark class metadata",
                    "reference_validation": (
                        "x_global evaluation matches f_global"
                        if has_valid_optimum_vector
                        else "provider optimum vector unavailable or dimension-incompatible; only bounds and scalar f_global were checked"
                    ),
                }

                def objective(x: np.ndarray, obj=instance) -> float:
                    return float(obj.evaluate(np.asarray(x, dtype=float)))

                problems[name] = ContinuousProblem(
                    name=name,
                    dimension=dimension,
                    lower_bound=lower,
                    upper_bound=upper,
                    objective=objective,
                    optimum=optimum,
                    family=suite_name,
                    metadata=metadata,
                )
                loaded += 1
            except Exception:
                skipped += 1

        diagnostics.append({
            "suite": suite_name,
            "status": "available" if loaded else "no_compatible_functions",
            "function_count": loaded,
            "message": f"{loaded} functions loaded for D={dimension}; {skipped} skipped (unsupported dimensions or provider metadata).",
        })

    return problems, diagnostics
