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
    cec_provider_info,
    load_opfunu_cec_benchmarks,
    opfunu_available,
)
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.plugins.manager import is_plugin_enabled


_LAST_BENCHMARK_PLUGIN_DIAGNOSTICS: list[dict[str, str]] = []


def get_benchmark_plugin_diagnostics() -> list[dict[str, str]]:
    return [dict(item) for item in _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS]


def get_benchmark_registry(
    dimension: int = 30,
    *,
    discover_plugins: bool = True,
    include_opfunu: bool = True,
    cec_years: tuple[int, ...] | None = None,
) -> dict[str, ContinuousProblem]:
    """Return built-in, selected optional-provider and third-party plugin benchmarks.

    ``cec_years`` narrows CEC discovery without changing the default behaviour:
    when omitted, all provider-supported years are considered.
    """
    global _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS
    _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS = []
    registry = classical_benchmarks(dimension)

    if cec_years is not None:
        requested_years = tuple(dict.fromkeys(int(year) for year in cec_years))
        unsupported = sorted(set(requested_years) - set(SUPPORTED_CEC_YEARS))
        if unsupported:
            raise ValueError(f"unsupported CEC provider years: {unsupported}")
    else:
        requested_years = SUPPORTED_CEC_YEARS

    if not discover_plugins:
        return registry

    if discover_plugins:
        try:
            candidates = entry_points(group="morp.benchmarks")
        except TypeError:  # Python 3.10 compatibility
            candidates = entry_points().get("morp.benchmarks", [])

        for point in sorted(candidates, key=lambda item: item.name.casefold()):
            if not is_plugin_enabled("benchmarks", point.name):
                _LAST_BENCHMARK_PLUGIN_DIAGNOSTICS.append({
                    "plugin": point.name,
                    "kind": "benchmark",
                    "status": "disabled",
                    "message": "Plugin is disabled by the local MORP plugin policy.",
                })
                continue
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

    if include_opfunu and opfunu_available() and requested_years:
        external, _ = load_opfunu_cec_benchmarks(dimension, years=requested_years)
        for name, problem in external.items():
            if name not in registry:
                registry[name] = problem

    return registry


def get_benchmark_suite_status(
    dimension: int = 30,
    *,
    cec_years: tuple[int, ...] | None = None,
) -> list[dict[str, Any]]:
    """Describe built-in, CEC and plugin suites without inventing availability.

    Plugin suite rows are derived from the problems actually returned by their
    registered providers. CEC rows are retained as selectable provider choices,
    including when the optional provider is not installed.
    """
    from metaheuristic_lab.metadata import slugify

    requested_years = SUPPORTED_CEC_YEARS if cec_years is None else tuple(
        dict.fromkeys(int(year) for year in cec_years)
    )
    unsupported = sorted(set(requested_years) - set(SUPPORTED_CEC_YEARS))
    if unsupported:
        raise ValueError(f"unsupported CEC provider years: {unsupported}")

    base_registry = get_benchmark_registry(
        dimension, include_opfunu=False, cec_years=(), discover_plugins=True
    )
    classical_count = sum(
        1 for problem in base_registry.values()
        if str(problem.metadata.get("suite", problem.family)).casefold() == "classical"
    )
    rows: list[dict[str, Any]] = [{
        "id": "classical",
        "suite_id": "classical",
        "name": "Classical",
        "family": "classical",
        "status": "available",
        "is_executable": True,
        "function_count": classical_count,
        "dimension": dimension,
        "provider": "MORP built-in implementations",
        "provider_version": None,
        "license_note": "MORP Apache-2.0",
        "source": "builtin",
    }]

    # Discover extension suites from their actual registered benchmark records.
    plugin_groups: dict[str, dict[str, Any]] = {}
    for problem in base_registry.values():
        details = dict(problem.metadata or {})
        suite_name = str(details.get("suite", problem.family or "Plugin"))
        if suite_name.casefold() == "classical":
            continue
        suite_id = str(details.get("suite_id") or slugify(suite_name))
        group = plugin_groups.setdefault(suite_id, {
            "id": suite_id,
            "suite_id": suite_id,
            "name": suite_name,
            "family": str(details.get("family", "plugin")),
            "status": "available",
            "is_executable": True,
            "function_count": 0,
            "dimension": dimension,
            "provider": str(details.get("provider", "Third-party benchmark plugin")),
            "provider_version": details.get("provider_version"),
            "license_note": str(details.get(
                "provider_license", "Declared by the plugin package; verify before redistribution"
            )),
            "source": "plugin",
        })
        group["function_count"] += 1

    rows.extend(plugin_groups[key] for key in sorted(plugin_groups))

    provider_info = cec_provider_info()
    diagnostic_by_name: dict[str, dict[str, Any]] = {}
    provider_incompatible = False
    if provider_info["available"] and requested_years:
        _, diagnostics = load_opfunu_cec_benchmarks(dimension, years=requested_years)
        diagnostic_by_name = {item["suite"]: item for item in diagnostics}
        provider_incompatible = any(item.get("status") == "incompatible" for item in diagnostics)

    for year in requested_years:
        name = f"CEC {year}"
        diagnostic = diagnostic_by_name.get(name, {})
        status = diagnostic.get(
            "status",
            "not_installed" if not provider_info["available"]
            else "incompatible" if provider_incompatible
            else "no_compatible_functions",
        )
        rows.append({
            "id": f"cec-{year}",
            "suite_id": f"cec-{year}",
            "name": name,
            "family": "cec",
            "status": status,
            "is_executable": status in {"available", "partial"},
            "function_count": int(diagnostic.get("function_count", 0)),
            "discovered_count": int(diagnostic.get("discovered_count", 0)),
            "skipped_count": int(diagnostic.get("skipped_count", 0)),
            "dimension": dimension,
            "provider": str(provider_info["distribution"]),
            "provider_version": str(provider_info["version"]),
            "license_note": "The optional OPFUNU-compatible provider is GPL-3.0 and is not bundled with MORP.",
            "install_hint": 'Install the optional provider with `pip install "morp[cec]"`; review GPL-3.0 obligations before redistributing an integrated environment.',
            "validation_level": "provider metadata check; not independent CEC technical-report certification",
            "source": "third-party",
        })
    return rows
