# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-128932982A9B22D5

from __future__ import annotations

import importlib
import importlib.metadata
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

from metaheuristic_lab.core.problem import ContinuousProblem


# OPFUNU / OPFUNU-core currently documents these CEC competition years.
# This is a provider-supported year list, not a claim that every CEC track,
# variant, or technical-report function from every year is included.
SUPPORTED_CEC_YEARS = (2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021, 2022)
CEC_PROVIDER_IMPORT_NAME = "opfunu"
CEC_PROVIDER_DISTRIBUTIONS = ("opfunu-core", "opfunu")
CEC_PROVIDER_LICENSE = "GPL-3.0-only (vendored third-party component; see vendor/opfunu_core-2026.0.dist-info/licenses/LICENSE.md)"
_VENDOR_ROOT = Path(__file__).resolve().parents[3] / "vendor"


def _load_provider() -> Any | None:
    # MORP ships OPFUNU-core source and benchmark data in vendor/, so CEC
    # discovery never depends on a network install or an external provider.
    if _VENDOR_ROOT.is_dir():
        vendor_path = str(_VENDOR_ROOT)
        if vendor_path not in sys.path:
            sys.path.insert(0, vendor_path)
    try:
        provider = importlib.import_module(CEC_PROVIDER_IMPORT_NAME)
        # Keep first catalog load deterministic and fast. Users can opt into
        # Numba acceleration separately; no JIT compile should occur at launch.
        try:
            benchmark_module = importlib.import_module("opfunu.benchmark")
        except ImportError:
            benchmark_module = None
        if benchmark_module is not None:
            benchmark_module.Benchmark.default_precompile = False
        return provider
    except ImportError:
        return None


def _provider_distribution() -> tuple[str, str]:
    for distribution_name in CEC_PROVIDER_DISTRIBUTIONS:
        try:
            return distribution_name, importlib.metadata.version(distribution_name)
        except importlib.metadata.PackageNotFoundError:
            continue
    return "unknown", "unknown"


def opfunu_available() -> bool:
    """Return whether the optional OPFUNU-compatible module can be imported."""
    return _load_provider() is not None


def cec_provider_info() -> dict[str, str | bool]:
    provider = _load_provider()
    distribution_name, distribution_version = _provider_distribution()
    version = (
        str(getattr(provider, "__version__", distribution_version))
        if provider is not None else "not installed"
    )
    return {
        "available": provider is not None,
        "distribution": distribution_name,
        "version": version,
        "license": CEC_PROVIDER_LICENSE,
    }


def _candidate_vectors(value: Any, dimension: int) -> list[np.ndarray]:
    if value is None:
        return []
    array = np.asarray(value, dtype=float)
    if array.ndim == 1:
        candidates = [array]
    elif array.ndim == 2:
        candidates = list(array)
    else:
        return []
    return [
        candidate.copy()
        for candidate in candidates
        if candidate.shape == (dimension,) and np.all(np.isfinite(candidate))
    ]


def _landscape(instance: Any) -> str:
    """Return only landscape classes explicitly declared by provider metadata."""
    if getattr(instance, "unimodal", None) is True:
        return "Unimodal"
    if getattr(instance, "modality", None) is True:
        return "Multimodal"
    if getattr(instance, "hybrid", None) is True:
        return "Hybrid"
    if getattr(instance, "composition", None) is True:
        return "Composition"
    return "Not declared by provider"


def _bounds(instance: Any, dimension: int) -> tuple[np.ndarray, np.ndarray]:
    lower_value = getattr(instance, "lb", None)
    upper_value = getattr(instance, "ub", None)
    if lower_value is None or upper_value is None:
        bounds = np.asarray(getattr(instance, "bounds", None), dtype=float)
        if bounds.shape == (2, dimension):
            lower_value, upper_value = bounds[0], bounds[1]
        elif bounds.shape == (dimension, 2):
            lower_value, upper_value = bounds[:, 0], bounds[:, 1]
        else:
            raise ValueError("provider did not expose compatible lb/ub or bounds metadata")
    lower = np.broadcast_to(np.asarray(lower_value, dtype=float), (dimension,)).copy()
    upper = np.broadcast_to(np.asarray(upper_value, dtype=float), (dimension,)).copy()
    if (
        not np.all(np.isfinite(lower))
        or not np.all(np.isfinite(upper))
        or np.any(lower >= upper)
    ):
        raise ValueError("provider returned invalid search bounds")
    return lower, upper


def load_opfunu_cec_benchmarks(
    dimension: int,
    years: tuple[int, ...] = SUPPORTED_CEC_YEARS,
    function_ids: tuple[int, ...] | None = None,
) -> tuple[dict[str, ContinuousProblem], list[dict[str, Any]]]:
    """Adapt OPFUNU/OPFUNU-core CEC classes to MORP ContinuousProblem objects.

    ``function_ids`` optionally limits construction to selected CEC functions.
    This is required for suites whose functions have different official dimensions.

    OPFUNU-core is shipped as a separate third-party component under GPL-3.0-only
    in vendor/. Provider metadata and supplied global reference vectors are checked,
    but this adapter does not independently prove
    global optimality or certify conformance to each CEC technical report.
    """
    if isinstance(dimension, bool) or not isinstance(dimension, int) or dimension < 2:
        raise ValueError("CEC benchmark dimension must be an integer >= 2")
    requested_years = tuple(dict.fromkeys(int(year) for year in years))
    if function_ids is None:
        requested_function_ids = None
    else:
        raw_function_ids = tuple(function_ids)
        if any(
            isinstance(function_id, bool)
            or not isinstance(function_id, (int, np.integer))
            or int(function_id) < 1
            for function_id in raw_function_ids
        ):
            raise ValueError("CEC function_ids must contain positive integer identifiers")
        requested_function_ids = tuple(dict.fromkeys(int(x) for x in raw_function_ids))
    unsupported = sorted(set(requested_years) - set(SUPPORTED_CEC_YEARS))
    if unsupported:
        raise ValueError(f"unsupported CEC provider years: {unsupported}")

    provider = _load_provider()
    if provider is None:
        return {}, [{
            "suite": f"CEC {year}",
            "status": "not_installed",
            "function_count": 0,
            "discovered_count": 0,
            "skipped_count": 0,
            "message": "Bundled CEC provider could not be imported; verify the vendor/opfunu package files.",
        } for year in requested_years]

    discover = getattr(provider, "get_functions_based_classname", None)
    if not callable(discover):
        return {}, [{
            "suite": "OPFUNU",
            "status": "incompatible",
            "function_count": 0,
            "discovered_count": 0,
            "skipped_count": 0,
            "message": "Provider does not expose get_functions_based_classname().",
        }]

    distribution_name, distribution_version = _provider_distribution()
    provider_version = str(getattr(provider, "__version__", distribution_version))
    provider_label = "OPFUNU-core" if distribution_name == "opfunu-core" else "OPFUNU"
    problems: dict[str, ContinuousProblem] = {}
    diagnostics: list[dict[str, Any]] = []

    for year in requested_years:
        suite_name = f"CEC {year}"
        try:
            discovered = list(discover(str(year)) or [])
            expected_module = f"opfunu.cec_based.cec{year}"
            classes = [
                candidate for candidate in discovered
                if not str(getattr(candidate, "__module__", "")).startswith("opfunu.cec_based.")
                or getattr(candidate, "__module__", "") == expected_module
            ]
        except Exception as exc:
            diagnostics.append({
                "suite": suite_name,
                "status": "error",
                "function_count": 0,
                "discovered_count": 0,
                "skipped_count": 0,
                "message": f"{type(exc).__name__}: {exc}",
            })
            continue

        loaded = 0
        skipped: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        for benchmark_class in sorted(
            classes, key=lambda item: getattr(item, "__name__", str(item)).casefold()
        ):
            class_name = getattr(benchmark_class, "__name__", str(benchmark_class))
            function_token = class_name
            year_suffix = str(year)
            if function_token.endswith(year_suffix):
                function_token = function_token[:-len(year_suffix)]
            match = re.search(r"F(\d+)$", function_token, flags=re.IGNORECASE)
            if not match:
                skipped.append({"class": class_name, "reason": "no CEC function identifier in class name"})
                continue

            function_id = int(match.group(1))
            name = f"CEC{year}-F{function_id:02d}"
            # Filter before constructing provider classes. Some suites (notably
            # CEC-2019 100-Digit Challenge) have per-function dimensions; creating
            # every class with one function's dimension can request nonexistent
            # rotation/shift files and abort the provider.
            if requested_function_ids is not None and function_id not in requested_function_ids:
                continue
            # The official CEC-2017 bound-constrained single-objective suite
            # withdraws F2; the final suite contains F1 and F3-F30 (29 functions).
            # Record the withdrawal explicitly; do not silently count it as a loaded function.
            if year == 2017 and function_id == 2:
                skipped.append({
                    "class": class_name,
                    "reason": "F2 is withdrawn from the final CEC-2017 bound-constrained suite.",
                })
                continue
            if name in seen_ids:
                skipped.append({"class": class_name, "reason": f"duplicate function identifier {name}"})
                continue
            seen_ids.add(name)

            try:
                try:
                    instance = benchmark_class(ndim=dimension, precompile=False)
                except TypeError as exc:
                    if "precompile" not in str(exc):
                        raise
                    instance = benchmark_class(ndim=dimension)
                lower, upper = _bounds(instance, dimension)
                optimum = float(instance.f_global)
                if not np.isfinite(optimum):
                    raise ValueError("provider returned a non-finite reference optimum")

                candidates = _candidate_vectors(getattr(instance, "x_global", None), dimension)
                optimum_vector: np.ndarray | None = None
                for candidate in candidates:
                    evaluated = float(instance.evaluate(candidate))
                    if np.isfinite(evaluated) and np.isclose(
                        evaluated, optimum, rtol=1e-6, atol=1e-7
                    ):
                        optimum_vector = candidate
                        break
                has_valid_optimum_vector = optimum_vector is not None
                if optimum_vector is None:
                    optimum_vector = (lower + upper) / 2.0
                    if candidates:
                        optimum_note = (
                            "Provider x_global candidates did not reproduce f_global; "
                            "visualization uses the bounds midpoint. The function remains "
                            "executable, but its optimum vector is not validated."
                        )
                        optimum_position = "Provider optimum vector failed validation"
                        reference_validation = "scalar f_global only; x_global candidate failed validation"
                    else:
                        optimum_note = (
                            "Provider did not expose a compatible global-optimum vector; "
                            "visualization uses the bounds midpoint for fixed coordinates."
                        )
                        optimum_position = "Reference vector unavailable from provider"
                        reference_validation = "scalar f_global only; x_global unavailable"
                else:
                    optimum_note = (
                        "Remaining plot coordinates are fixed at a provider-supplied "
                        "global-optimum vector whose objective value was reproduced."
                    )
                    optimum_position = "Provider-supplied global optimum vector"
                    reference_validation = "x_global evaluation matches f_global"

                center = float(np.mean(optimum_vector[:2]))
                radius = min(10.0, 0.1 * float(np.min(upper[:2] - lower[:2])))
                plot_lower = max(float(np.max(lower[:2] - radius)), center - radius)
                plot_upper = min(float(np.min(upper[:2] + radius)), center + radius)
                if not plot_lower < plot_upper:
                    plot_lower = float(np.max(lower[:2]))
                    plot_upper = float(np.min(upper[:2]))

                metadata = {
                    "suite": suite_name,
                    "suite_id": f"cec-{year}",
                    "benchmark_id": name.casefold(),
                    "cec_year": year,
                    "function_id": function_id,
                    "provider": provider_label,
                    "provider_distribution": distribution_name,
                    "provider_version": provider_version,
                    "provider_license": CEC_PROVIDER_LICENSE,
                    "provider_class": class_name,
                    "equation": str(getattr(
                        instance, "latex_formula",
                        "CEC benchmark function; see the suite technical report.",
                    )),
                    "description": str(getattr(instance, "name", name)),
                    "landscape": _landscape(instance),
                    "landscape_classification_source": (
                        "provider metadata"
                        if any(getattr(instance, key, None) is True
                               for key in ("unimodal", "modality", "hybrid", "composition"))
                        else "not declared"
                    ),
                    "separability": (
                        "Separable" if getattr(instance, "separable", None) is True
                        else "Non-separable" if getattr(instance, "separable", None) is False
                        else "Not declared by provider"
                    ),
                    "separability_classification_source": (
                        "provider metadata" if getattr(instance, "separable", None) is not None
                        else "not declared"
                    ),
                    "track": next((
                        str(getattr(instance, key))
                        for key in ("track", "track_name", "competition_track")
                        if getattr(instance, key, None) not in (None, "")
                    ), None),
                    "convexity": (
                        "Convex" if bool(getattr(instance, "convex", False))
                        else "Non-convex / not declared convex"
                    ),
                    "smoothness": (
                        "Differentiable" if bool(getattr(instance, "differentiable", False))
                        else "Not differentiable everywhere / not declared"
                    ),
                    "optimum_position": optimum_position,
                    "optimum_coordinate": float(np.mean(optimum_vector)),
                    "optimum_vector": optimum_vector.tolist() if has_valid_optimum_vector else None,
                    "visualization_bounds": [plot_lower, plot_upper],
                    "plot_note": optimum_note,
                    "reference_optimum_source": f"{provider_label} benchmark class metadata",
                    "reference_validation": reference_validation,
                    "validation_level": "provider metadata check; not independent CEC certification",
                }

                def objective(x: np.ndarray, obj=instance) -> float:
                    value = float(obj.evaluate(np.asarray(x, dtype=float)))
                    if not np.isfinite(value):
                        raise ValueError("provider returned a non-finite objective value")
                    return value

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
            except SystemExit as exc:
                # OPFUNU releases may call sys.exit() when a data file or
                # dimension is unsupported. A third-party provider must never
                # be allowed to terminate MORP's API process.
                skipped.append({
                    "class": class_name,
                    "reason": f"SystemExit: provider aborted while loading this function ({exc})",
                })
            except Exception as exc:
                skipped.append({
                    "class": class_name,
                    "reason": f"{type(exc).__name__}: {exc}",
                })

        if year == 2017 and 30 not in {
            int(re.search(r"F(\\d+)$", getattr(item, "__name__", "")[:-4]).group(1))
            for item in classes
            if re.search(r"F(\\d+)$", getattr(item, "__name__", "")[:-4])
        }:
            skipped.append({
                "class": "F302017",
                "reason": "F30 is part of the final 29-function suite but is absent from the bundled OPFUNU-core 2026.0 class set.",
            })
        diagnostics.append({
            "suite": suite_name,
            "status": (
                "partial" if loaded and skipped
                else "available" if loaded
                else "no_compatible_functions"
            ),
            "function_count": loaded,
            "discovered_count": (30 if year == 2017 else len(classes)),
            "skipped_count": len(skipped),
            "skipped_functions": skipped[:50],
            "message": (
                f"{loaded} functions loaded for D={dimension}; "
                f"{len(skipped)} skipped (unsupported dimensions or provider metadata)."
            ),
        })

    return problems, diagnostics
