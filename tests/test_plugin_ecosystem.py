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
from metaheuristic_lab.benchmarks.opfunu_provider import load_opfunu_cec_benchmarks
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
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
