# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-36CFC72FC8B8B457

from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any

from metaheuristic_lab.benchmarks.classical import classical_benchmarks
from metaheuristic_lab.benchmarks.opfunu_provider import (
    SUPPORTED_CEC_YEARS,
    load_opfunu_cec_benchmarks,
    opfunu_available,
)
from metaheuristic_lab.core.problem import ContinuousProblem


_LAST_BENCHMARK_PLUGIN_DIAGNOSTICS: list[dict[str, str]] = []


def get_benchmark_plugin_diagnostics() -> list[dict[str, str]]:
    return [dict(item) for item in _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS]


def get_benchmark_registry(
    dimension: int = 30,
    *,
    discover_plugins: bool = True,
    include_opfunu: bool = True,
) -> dict[str, ContinuousProblem]:
    """Return built-in, optional-provider and third-party plugin benchmarks.

    Third-party providers are discovered through the ``morp.benchmarks`` entry-point
    group. Each entry point must resolve to a callable accepting ``dimension`` and
    returning a mapping of unique names to ContinuousProblem objects.
    """
    global _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS
    _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS = []
    registry = classical_benchmarks(dimension)
    if not discover_plugins:
        return registry

    try:
        candidates = entry_points(group="morp.benchmarks")
    except TypeError:  # Python 3.10 compatibility
        candidates = entry_points().get("morp.benchmarks", [])

    for point in sorted(candidates, key=lambda item: item.name.casefold()):
        try:
            provider = point.load()
            if not callable(provider):
                raise TypeError("entry point must resolve to a callable provider")
            supplied = provider(dimension=dimension)
            if not isinstance(supplied, dict):
                raise TypeError("provider must return dict[str, ContinuousProblem]")
            staged: dict[str, ContinuousProblem] = {}
            for name, problem in supplied.items():
                if not isinstance(name, str) or not isinstance(problem, ContinuousProblem):
                    raise TypeError("provider entries must map string names to ContinuousProblem objects")
                if name != problem.name:
                    raise ValueError(
                        f"benchmark plugin key {name!r} must match problem.name {problem.name!r}"
                    )
                if name in registry or name in staged:
                    raise ValueError(f"benchmark plugin {point.name!r} duplicates {name!r}")
                problem.metadata.setdefault("suite", f"Plugin: {point.name}")
                problem.metadata.setdefault("provider", f"entry-point:{point.name}")
                problem.metadata.setdefault(
                    "provider_license",
                    "Declared by the plugin package; verify before redistribution",
                )
                staged[name] = problem
            registry.update(staged)
            loaded = len(staged)
            _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS.append({
                "plugin": point.name,
                "kind": "benchmark",
                "status": "loaded",
                "message": f"{loaded} benchmark(s) registered for D={dimension}.",
            })
        except Exception as exc:
            # A broken optional plugin must not make the built-in catalog unavailable.
            _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS.append({
                "plugin": point.name,
                "kind": "benchmark",
                "status": "error",
                "message": f"{type(exc).__name__}: {exc}",
            })
            continue

    if include_opfunu and opfunu_available():
        external, _ = load_opfunu_cec_benchmarks(dimension)
        for name, problem in external.items():
            if name not in registry:
                registry[name] = problem

    return registry


def get_benchmark_suite_status(dimension: int = 30) -> list[dict[str, Any]]:
    """Describe built-in and optional suite availability without implying validation."""
    builtins = classical_benchmarks(dimension)
    rows: list[dict[str, Any]] = [{
        "id": "classical",
        "name": "Classical",
        "status": "available",
        "is_executable": True,
        "function_count": len(builtins),
        "dimension": dimension,
        "provider": "MORP built-in implementations",
        "license_note": "MORP Apache-2.0",
    }]
    installed = opfunu_available()
    if installed:
        _, diagnostics = load_opfunu_cec_benchmarks(dimension)
        diagnostic_by_name = {item["suite"]: item for item in diagnostics}
    else:
        diagnostic_by_name = {}

    for year in SUPPORTED_CEC_YEARS:
        name = f"CEC {year}"
        diagnostic = diagnostic_by_name.get(name, {})
        status = diagnostic.get("status", "not_installed")
        rows.append({
            "id": f"cec-{year}",
            "name": name,
            "status": status,
            "is_executable": status == "available",
            "function_count": int(diagnostic.get("function_count", 0)),
            "dimension": dimension,
            "provider": "Optional OPFUNU adapter" if installed else "Optional external provider",
            "license_note": "OPFUNU is GPL-3.0 and is not bundled with MORP.",
            "install_hint": "PyPI OPFUNU 1.0.4 declares Python >=3.7,<3.12; with MORP use Python 3.10 or 3.11, install separately, and review GPL-3.0 terms before redistributing an integrated environment.",
        })
    return rows
