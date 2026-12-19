# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-METADATA-TESTS-0150

from __future__ import annotations

import sys
import types

import numpy as np
import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.algorithms.catalog import algorithm_record
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.classical import classical_benchmarks
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.engineering.registry import get_engineering_registry
from metaheuristic_lab.metadata import (
    TAG_SCHEMA_VERSION,
    benchmark_record,
    filter_records,
    tag_catalog,
    validate_parameter_schema,
)
from metaheuristic_lab.api import app


client = TestClient(app)


def test_builtin_algorithm_records_expose_tags_capabilities_and_parameter_schema():
    pso = algorithm_record("PSO")
    assert "algorithm-family:swarm" in pso["tags"]
    assert "search-structure:population-based" in pso["tags"]
    assert pso["capabilities"]["objective_modes"] == ["single-objective"]
    assert pso["capabilities"]["variable_types"] == ["continuous"]
    assert pso["capabilities"]["population_based"] is True
    assert {item["key"] for item in pso["parameter_schema"]} >= {
        "population_size", "inertia_start", "inertia_end", "cognitive", "social"
    }

    sa = algorithm_record("SA")
    assert "search-structure:single-solution" in sa["tags"]
    assert sa["capabilities"]["population_based"] is False


def test_algorithm_plugin_metadata_can_declare_safe_parameters_tags_and_capabilities(monkeypatch):
    import metaheuristic_lab.algorithms.registry as registry_module
    from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
    from metaheuristic_lab.core.result import OptimizationResult

    class PluginOptimizer(OptimizationAlgorithm):
        morp_metadata = {
            "family": "swarm",
            "description": "Metadata-rich test plugin.",
            "tags": ["research:test-plugin"],
            "parameters": [
                {
                    "key": "learning_rate",
                    "label": "Learning rate",
                    "type": "number",
                    "default": 0.25,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.05,
                }
            ],
            "capabilities": {"supports_restart": True},
        }

        def optimize(self, problem, *, seed, max_evals, progress_callback=None):
            point = np.zeros(problem.dimension)
            value = problem.evaluate(point)
            return OptimizationResult(
                point, value, 1, 0.0, [], seed, "PluginOptimizer", problem.name
            )

    class Point:
        name = "PluginOptimizer"
        group = "morp.algorithms"

        @staticmethod
        def load():
            return PluginOptimizer

    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [Point()])
    registry = get_algorithm_registry()
    record = next(item for item in registry.records() if item["id"] == "PluginOptimizer")
    assert "research:test-plugin" in record["tags"]
    assert record["parameter_schema"][0]["key"] == "learning_rate"
    assert record["capabilities"]["plugin_declared"] == {"supports_restart": True}


def test_parameter_schema_rejects_non_json_and_unsupported_fields():
    with pytest.raises(ValueError, match="unsupported fields"):
        validate_parameter_schema([{
            "key": "callback",
            "type": "string",
            "default": "safe",
            "callable": lambda: None,
        }])
    with pytest.raises(ValueError, match="JSON-safe"):
        validate_parameter_schema([{
            "key": "choice",
            "type": "select",
            "default": "a",
            "options": ["a", object()],
        }])



def test_builtin_only_benchmark_registry_keeps_optional_provider_excluded():
    registry = get_benchmark_registry(5, discover_plugins=False, include_pysoa_classical=False)
    assert len(registry) == 17
    assert all(item.family == "classical" for item in registry.values())

def test_classical_benchmark_records_have_stable_ids_and_scientific_tags():
    problems = classical_benchmarks(5)
    sphere = benchmark_record(problems["Sphere"])
    rastrigin = benchmark_record(problems["Rastrigin"])
    assert sphere["id"] == "sphere"
    assert "benchmark-suite:classical" in sphere["tags"]
    assert "landscape:unimodal" in sphere["tags"]
    assert "separability:separable" in sphere["tags"]
    assert "landscape:multimodal" in rastrigin["tags"]
    assert rastrigin["tag_sources"]["landscape:multimodal"] == "landscape metadata"


def test_tag_catalog_and_filtering_support_any_and_all_semantics():
    records = [
        {"id": "a", "name": "A", "tags": ["landscape:unimodal", "separability:separable"]},
        {"id": "b", "name": "B", "tags": ["landscape:multimodal", "separability:separable"]},
    ]
    assert [item["id"] for item in filter_records(records, tags=["landscape:unimodal"])] == ["a"]
    assert filter_records(
        records,
        tags=["separability:separable", "landscape:multimodal"],
        tag_match="all",
    )[0]["id"] == "b"
    catalog = tag_catalog(entity_type="benchmark", records=records)
    assert catalog["schema_version"] == TAG_SCHEMA_VERSION
    assert "landscape:unimodal" in {item["id"] for item in catalog["tags"]}


def test_api_exposes_shared_tag_catalog_and_registry_overview():
    tags = client.get("/api/v1/metadata/tags?entity_type=all&dimension=5")
    assert tags.status_code == 200
    assert tags.json()["schema_version"] == TAG_SCHEMA_VERSION
    assert any(item["id"] == "landscape:multimodal" for item in tags.json()["tags"])

    overview = client.get("/api/v1/registry/overview?dimension=5")
    assert overview.status_code == 200
    payload = overview.json()
    assert payload["project_version"] == "1.7.0"
    assert payload["counts"]["algorithms"] >= 8
    assert payload["counts"]["benchmarks"] >= 17
    assert payload["counts"]["engineering_problems"] == 13


def test_algorithm_and_benchmark_endpoints_filter_by_tag_and_query():
    algorithms = client.get("/api/v1/algorithms", params={"tag": "algorithm-family:swarm"})
    assert algorithms.status_code == 200
    assert algorithms.json()
    assert all("algorithm-family:swarm" in item["tags"] for item in algorithms.json())

    benchmarks = client.get(
        "/api/v1/benchmarks",
        params=[("dimension", 5), ("tag", "landscape:multimodal"), ("q", "rastrigin")],
    )
    assert benchmarks.status_code == 200
    assert [item["name"] for item in benchmarks.json()] == ["Rastrigin"]


def test_cec_catalog_only_loads_selected_year_and_exposes_declared_track_metadata(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F12017:
        name = "F1: Test shifted sphere"
        lb = -100.0
        ub = 100.0
        f_global = 5.0
        unimodal = True
        separable = True
        track = "single-objective"

        def __init__(self, ndim, precompile=None):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x) + 5.0)

    class F12022:
        name = "F1: Test 2022 sphere"
        lb = -100.0
        ub = 100.0
        f_global = 0.0
        modality = True

        def __init__(self, ndim, precompile=None):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x))

    F12017.__module__ = "opfunu.cec_based.cec2017"
    F12022.__module__ = "opfunu.cec_based.cec2022"
    fake.get_functions_based_classname = lambda year: (
        [F12017] if year == "2017" else [F12022] if year == "2022" else []
    )
    monkeypatch.setitem(sys.modules, "opfunu", fake)

    response = client.get(
        "/api/v1/cec/catalog",
        params=[("dimension", 5), ("year", 2017), ("year", 2022)],
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["selected_years"] == [2017, 2022]
    assert {item["cec_year"] for item in payload["functions"]} == {2017, 2022}
    assert payload["tracks"] == ["single-objective"]
    assert payload["track_metadata_available"] is True
    assert "landscape:unimodal" in next(
        item["tags"] for item in payload["functions"] if item["cec_year"] == 2017
    )
    assert "landscape:multimodal" in next(
        item["tags"] for item in payload["functions"] if item["cec_year"] == 2022
    )

    selected = client.get(
        "/api/v1/benchmarks",
        params=[("dimension", 5), ("cec_year", 2017)],
    )
    assert selected.status_code == 200
    selected_cec_years = {
        item["cec_year"] for item in selected.json() if item["cec_year"] is not None
    }
    assert selected_cec_years == {2017}


def test_cec_catalog_rejects_unsupported_year():
    response = client.get("/api/v1/cec/catalog?year=2099")
    assert response.status_code == 422


def test_engineering_metadata_has_common_objective_variable_and_constraint_tags():
    response = client.get("/api/v1/engineering/problems")
    assert response.status_code == 200
    welded = next(item for item in response.json() if item["id"] == "welded_beam")
    assert "benchmark-suite:engineering" in welded["tags"]
    objective_tag = (
        "optimization:multi-objective"
        if welded["problem_type"] == "multiobjective"
        else "optimization:single-objective"
    )
    assert objective_tag in welded["tags"]
    assert "constraint-model:constrained" in welded["tags"]

    filtered = client.get(
        "/api/v1/engineering/problems",
        params={"tag": "optimization:multi-objective"},
    )
    assert filtered.status_code == 200
    assert filtered.json()
    assert all("optimization:multi-objective" in item["tags"] for item in filtered.json())

    custom_metadata = get_engineering_registry(discover_plugins=False).list()[0].metadata(source="custom")
    assert "source:custom" in custom_metadata["tags"]
    assert "source:builtin" not in custom_metadata["tags"]


def test_cec_catalog_filters_by_function_track_and_scientific_tags(monkeypatch):
    fake = types.ModuleType("opfunu")
    fake.__version__ = "test-version"

    class F12017:
        name = "F1: Declared unimodal track test"
        lb = -10.0
        ub = 10.0
        f_global = 2.0
        unimodal = True
        separable = True
        track = "single-objective"

        def __init__(self, ndim, precompile=None):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x) + 2.0)

    class F32017:
        name = "F3: Declared multimodal track test"
        lb = -10.0
        ub = 10.0
        f_global = 0.0
        modality = True
        separable = False
        track = "single-objective"

        def __init__(self, ndim, precompile=None):
            self.x_global = np.zeros(ndim)

        def evaluate(self, x):
            return float(np.dot(x, x))

    F12017.__module__ = "opfunu.cec_based.cec2017"
    F32017.__module__ = "opfunu.cec_based.cec2017"
    fake.get_functions_based_classname = lambda year: [F12017, F32017] if year == "2017" else []
    monkeypatch.setitem(sys.modules, "opfunu", fake)
    response = client.get(
        "/api/v1/cec/catalog",
        params=[
            ("dimension", 5), ("year", 2017), ("function_id", 1),
            ("track", "single-objective"), ("tag", "landscape:unimodal"),
        ],
    )
    assert response.status_code == 200
    payload = response.json()
    assert [item["function_id"] for item in payload["functions"]] == [1]
    assert payload["function_counts_by_year"] == {"2017": 1}
    assert payload["function_ids_by_year"] == {"2017": [1, 3]}
    assert payload["tracks"] == ["single-objective"]


def test_suite_status_discovers_plugin_suites_dynamically(monkeypatch):
    import metaheuristic_lab.benchmarks.registry as registry_module

    def provider(*, dimension):
        return {
            "Plugin Sphere A": ContinuousProblem(
                "Plugin Sphere A", dimension, -5.0, 5.0,
                lambda x: float(np.dot(x, x)),
                metadata={"suite": "Research Plugin Suite", "provider": "entry-point:test-suite",
                          "provider_license": "MIT"},
            ),
            "Plugin Sphere B": ContinuousProblem(
                "Plugin Sphere B", dimension, -5.0, 5.0,
                lambda x: float(np.dot(x, x)),
                metadata={"suite": "Research Plugin Suite", "provider": "entry-point:test-suite",
                          "provider_license": "MIT"},
            ),
        }

    class Point:
        name = "test-suite"

        @staticmethod
        def load():
            return provider

    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [Point()])
    suites = registry_module.get_benchmark_suite_status(4, cec_years=())
    plugin = next(item for item in suites if item["id"] == "research-plugin-suite")
    assert plugin["function_count"] == 2
    assert plugin["is_executable"] is True
    assert plugin["license_note"] == "MIT"
