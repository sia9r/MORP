# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-7C097344D750553B

from __future__ import annotations

import sys
import types

import numpy as np

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.opfunu_provider import (
    SUPPORTED_CEC_YEARS,
    load_opfunu_cec_benchmarks,
)
from metaheuristic_lab.benchmarks.cec_audit import run_cec_audit
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry, get_benchmark_suite_status
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult


class _FakeEntryPoint:
    def __init__(self, name, factory):
        self.name = name
        self.group = "morp.algorithms"
        self._factory = factory

    def load(self):
        return self._factory


class _TinyPlugin(OptimizationAlgorithm):
    name = "TinyPlugin"
    family = "plugin"
    description = "A test-only plugin optimizer."

    def optimize(self, problem, *, seed, max_evals, progress_callback=None):
        point = np.zeros(problem.dimension)
        value = problem.evaluate(point)
        return OptimizationResult(
            point, value, 1, 0.0,
            [{"nfe": 1, "best_so_far": value, "population_diversity": None}],
            seed, self.name, problem.name,
        )


def test_algorithm_entry_point_plugins_are_discovered(monkeypatch):
    import metaheuristic_lab.algorithms.registry as registry_module

    monkeypatch.setattr(
        registry_module,
        "entry_points",
        lambda **kwargs: [_FakeEntryPoint("TinyPlugin", _TinyPlugin)],
    )
    registry = get_algorithm_registry()
    assert "TinyPlugin" in registry.names()
    assert registry.create("TinyPlugin").name == "TinyPlugin"
    assert registry.plugin_diagnostics[0]["status"] == "loaded"


def test_benchmark_entry_point_plugins_are_discovered(monkeypatch):
    import metaheuristic_lab.benchmarks.registry as registry_module

    def provider(*, dimension):
        return {
            "PluginSphere": ContinuousProblem(
                "PluginSphere", dimension, -5.0, 5.0,
                lambda x: float(np.dot(x, x)),
                metadata={"suite": "Plugin test", "equation": "sum(x²)"},
            )
        }

    class Point:
        name = "plugin-suite"

        @staticmethod
        def load():
            return provider

    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [Point()])
    benchmarks = get_benchmark_registry(3, include_opfunu=False)
    assert "PluginSphere" in benchmarks
    assert benchmarks["PluginSphere"].evaluate([1, 2, 3]) == 14.0


def test_opfunu_cec_adapter_wraps_external_reference_data(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F12017:
        name = "F1: Test shifted sphere"
        latex_formula = "f(x) = sum((x-o)^2) + 5"
        lb = -100.0
        ub = 100.0
        f_global = 5.0
        unimodal = True
        modality = False
        separable = True
        convex = True
        differentiable = True

        def __init__(self, ndim):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x) + 5.0)

    fake.get_functions_based_classname = lambda year: [F12017] if year == "2017" else []
    monkeypatch.setitem(sys.modules, "opfunu", fake)

    problems, diagnostics = load_opfunu_cec_benchmarks(5, years=(2017,))
    problem = problems["CEC2017-F01"]
    assert problem.evaluate(np.zeros(5)) == 5.0
    assert problem.optimum == 5.0
    assert problem.metadata["suite"] == "CEC 2017"
    assert problem.metadata["reference_validation"] == "x_global evaluation matches f_global"
    assert diagnostics[0]["status"] == "available"



def test_supported_cec_years_cover_all_opfunu_documented_competition_years():
    assert SUPPORTED_CEC_YEARS == (
        2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021, 2022,
    )


def test_cec_adapter_selects_matching_vector_from_multiple_global_optima(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F22017:
        name = "F2: Multiple global optima test"
        lb = -5.0
        ub = 5.0
        f_global = 3.0

        def __init__(self, ndim):
            self.x_global = [np.ones(ndim), np.zeros(ndim)]

        def evaluate(self, x):
            return float(np.dot(x, x) + 3.0)

    fake.get_functions_based_classname = lambda year: [F22017] if year == "2017" else []
    monkeypatch.setitem(sys.modules, "opfunu", fake)
    problems, diagnostics = load_opfunu_cec_benchmarks(4, years=(2017,))
    problem = problems["CEC2017-F02"]
    assert problem.metadata["optimum_vector"] == [0.0, 0.0, 0.0, 0.0]
    assert diagnostics[0]["function_count"] == 1
    assert diagnostics[0]["skipped_count"] == 0


def test_cec_audit_checks_reference_and_deterministic_probes(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F12017:
        name = "F1: Shifted sphere"
        lb = -10.0
        ub = 10.0
        f_global = 2.0

        def __init__(self, ndim):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x) + 2.0)

    fake.get_functions_based_classname = lambda year: [F12017] if year == "2017" else []
    monkeypatch.setitem(sys.modules, "opfunu", fake)
    report = run_cec_audit(dimension=3, years=(2017,), probes=3, seed=7)
    assert report["status"] == "passed"
    assert report["summary"]["passed_function_count"] == 1
    assert report["functions"][0]["reference_vector_matches_f_global"] is True


def test_cec_adapter_reports_partial_coverage_when_some_functions_are_skipped(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F12017:
        name = "F1: Compatible sphere"
        lb = -10.0
        ub = 10.0
        f_global = 0.0

        def __init__(self, ndim):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x))

    class F22017:
        def __init__(self, ndim):
            raise ValueError("unsupported dimension for this function")

    fake.get_functions_based_classname = lambda year: [F12017, F22017] if year == "2017" else []
    monkeypatch.setitem(sys.modules, "opfunu", fake)

    problems, diagnostics = load_opfunu_cec_benchmarks(5, years=(2017,))
    assert list(problems) == ["CEC2017-F01"]
    assert diagnostics[0]["status"] == "partial"
    assert diagnostics[0]["function_count"] == 1
    assert diagnostics[0]["discovered_count"] == 2
    assert diagnostics[0]["skipped_count"] == 1

    suites = get_benchmark_suite_status(5, cec_years=(2017,))
    cec = next(item for item in suites if item["id"] == "cec-2017")
    assert cec["status"] == "partial"
    assert cec["is_executable"] is True
    assert cec["function_count"] == 1
    assert cec["skipped_count"] == 1
