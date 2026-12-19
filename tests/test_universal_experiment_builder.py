# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-C6B50DD103595A0D

from __future__ import annotations

import csv

from fastapi.testclient import TestClient

from metaheuristic_lab.api import app
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.experiments.planner import build_experiment_plan
from metaheuristic_lab.statistics.analytics import analyze_experiment_directory

client = TestClient(app)


def test_planner_expands_algorithm_benchmark_dimension_matrix():
    plan = build_experiment_plan(
        algorithm_names=["PSO", "DE"],
        benchmark_names=["Sphere", "Rastrigin"],
        dimensions=[2, 5, 10],
        runs=4,
        max_evals=40,
        population_size=6,
    )
    assert plan["is_valid"] is True
    assert plan["dimensions"] == [2, 5, 10]
    assert plan["counts"] == {
        "algorithm_count": 2,
        "benchmark_count": 2,
        "dimension_count": 3,
        "matrix_cells": 12,
        "ready_cells": 12,
        "incompatible_cells": 0,
        "runs_per_cell": 4,
        "total_runs": 48,
        "max_evals_per_run": 40,
        "aggregate_nfe_budget": 1920,
    }
    assert len(plan["matrix"]) == 12
    assert all(cell["status"] == "ready" for cell in plan["matrix"])


def test_planner_reports_unknown_function_as_incompatible_not_ready():
    plan = build_experiment_plan(
        algorithm_names=["RandomSearch"],
        benchmark_names=["not-a-registered-function"],
        dimension=3,
        runs=1,
        max_evals=4,
        population_size=4,
    )
    assert plan["is_valid"] is False
    assert plan["counts"]["incompatible_cells"] == 1
    assert "not available at D=3" in plan["matrix"][0]["reasons"][0]


def test_multi_dimension_batch_execution_and_analytics_are_separated(tmp_path):
    output = tmp_path / "multi_dimension_case"
    result = run_experiment_suite(
        algorithm_names=["RandomSearch"],
        benchmark_names=["Sphere"],
        dimension=[2, 4],
        runs=2,
        max_evals=5,
        population_size=4,
        base_seed=17,
        output_dir=output,
    )
    assert result["total_runs"] == 4
    with (output / "runs.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert {int(row["dimension"]) for row in rows} == {2, 4}
    assert len(rows) == 4

    analytics = analyze_experiment_directory(output)
    assert analytics["protocol"]["dimensions"] == [2, 4]
    assert analytics["protocol"]["benchmark_count"] == 2
    assert {row["benchmark"] for row in analytics["summary"]} == {
        "Sphere (D=2)", "Sphere (D=4)"
    }
    assert len(analytics["curves"]) == 2


def test_experiment_plan_api_accepts_multi_dimension_and_parameter_overrides():
    response = client.post("/api/v1/experiments/plan", json={
        "algorithms": ["PSO", "DE"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "dimensions": [2, 4],
        "algorithm_parameters": {
            "PSO": {"population_size": 6, "inertia_start": 0.8, "inertia_end": 0.3},
            "DE": {"population_size": 6, "differential_weight": 0.6},
        },
        "runs": 3,
        "max_evals": 20,
        "population_size": 6,
    })
    assert response.status_code == 200
    plan = response.json()
    assert plan["is_valid"] is True
    assert plan["dimensions"] == [2, 4]
    assert plan["counts"]["total_runs"] == 12


def test_experiment_plan_api_rejects_duplicate_dimensions():
    response = client.post("/api/v1/experiments/plan", json={
        "algorithms": ["RandomSearch"],
        "benchmarks": ["Sphere"],
        "dimensions": [2, 2],
        "runs": 1,
        "max_evals": 5,
        "population_size": 4,
    })
    assert response.status_code == 422


def test_experiment_plan_api_returns_incompatible_cells_for_missing_benchmarks():
    response = client.post("/api/v1/experiments/plan", json={
        "algorithms": ["RandomSearch"],
        "benchmarks": ["not-a-registered-function"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 5,
        "population_size": 4,
    })
    assert response.status_code == 200
    assert response.json()["is_valid"] is False
    assert response.json()["counts"]["incompatible_cells"] == 1


def test_background_job_executes_all_selected_dimensions_and_reports_progress():
    import time

    response = client.post("/api/v1/experiments/jobs", json={
        "algorithms": ["PSO"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "dimensions": [2, 3],
        "algorithm_parameters": {"PSO": {
            "population_size": 4, "inertia_start": 0.8, "inertia_end": 0.3,
            "cognitive": 1.7, "social": 2.1,
        }},
        "runs": 1,
        "max_evals": 5,
        "population_size": 4,
        "seed": 31,
        "experiment_name": "v017_multi_dimension_job_test",
    })
    assert response.status_code == 202
    created = response.json()
    assert created["total_runs"] == 2
    assert created["dimensions"] == [2, 3]

    final = created
    for _ in range(200):
        current = client.get(f"/api/v1/experiments/jobs/{created['job_id']}")
        assert current.status_code == 200
        final = current.json()
        if final["status"] in {"completed", "failed"}:
            break
        time.sleep(0.025)
    assert final["status"] == "completed", final.get("error")
    assert final["completed_runs"] == 2
    assert final["total_runs"] == 2
    assert final["current_dimension"] in {2, 3}
    assert "runs.csv" in final["files"]
    with open(f"{final['output_dir']}/runs.csv", encoding="utf-8-sig", newline="") as handle:
        run_rows = list(csv.DictReader(handle))
    assert len(run_rows) == 2
    assert {int(row["dimension"]) for row in run_rows} == {2, 3}
    assert all('"inertia_start": 0.8' in row["algorithm_parameters"] for row in run_rows)


def test_plugin_parameter_schema_supports_boolean_string_and_select(monkeypatch):
    import metaheuristic_lab.api as api_module

    class Info:
        parameters = (
            {"key": "enabled", "type": "boolean", "default": True},
            {"key": "mode", "type": "select", "default": "balanced", "options": ["fast", "balanced"]},
            {"key": "label", "type": "string", "default": "standard"},
            {"key": "weight", "type": "number", "default": 1.0, "min": 0.0, "max": 2.0},
        )

    class Registry:
        @staticmethod
        def info(name):
            assert name == "ExternalOptimizer"
            return Info()

    monkeypatch.setattr(api_module, "get_algorithm_registry", lambda: Registry())
    normalized = api_module._normalize_plugin_parameters("ExternalOptimizer", {
        "enabled": False,
        "mode": "fast",
        "label": "research-run",
        "weight": 1.5,
    })
    assert normalized == {
        "enabled": False,
        "mode": "fast",
        "label": "research-run",
        "weight": 1.5,
    }


def test_planner_rejects_plugin_declared_multiobjective_algorithm(monkeypatch):
    import metaheuristic_lab.experiments.planner as planner_module
    from metaheuristic_lab.benchmarks.registry import get_benchmark_registry

    class PluginInfo:
        capabilities = {
            "objective_modes": ["single-objective"],
            "variable_types": ["continuous"],
            "problem_interfaces": ["ContinuousProblem"],
            "minimum_population_size": 2,
            "plugin_declared": {"objective_modes": ["multi-objective"]},
        }

    class PluginRegistry:
        @staticmethod
        def names():
            return ["MOPlugin"]

        @staticmethod
        def info(name):
            assert name == "MOPlugin"
            return PluginInfo()

        @staticmethod
        def factory(name):
            assert name == "MOPlugin"
            return type("MOPluginFactory", (), {"minimum_population_size": 2})

    monkeypatch.setattr(planner_module, "get_algorithm_registry", lambda: PluginRegistry())
    monkeypatch.setattr(
        planner_module, "get_benchmark_registry", lambda dimension, **kwargs: get_benchmark_registry(dimension, **kwargs)
    )
    plan = planner_module.build_experiment_plan(
        algorithm_names=["MOPlugin"], benchmark_names=["Sphere"], dimension=3,
        runs=1, max_evals=8, population_size=4,
    )
    assert plan["is_valid"] is False
    assert any("single-objective" in reason for reason in plan["matrix"][0]["reasons"])



def test_planner_keeps_official_fixed_dimension_cec_functions_once(monkeypatch):
    import metaheuristic_lab.experiments.planner as planner_module
    from metaheuristic_lab.core.problem import ContinuousProblem

    problem = ContinuousProblem(
        name="CEC2019-F01", dimension=9, lower_bound=-8192, upper_bound=8192,
        objective=lambda x: float((x ** 2).sum() + 1), optimum=1,
        family="CEC 2019",
        metadata={"suite": "CEC 2019", "dimension_fixed": True},
    )
    monkeypatch.setattr(
        planner_module, "get_benchmark_registry",
        lambda dimension, **kwargs: {"CEC2019-F01": problem},
    )
    plan = planner_module.build_experiment_plan(
        algorithm_names=["RandomSearch"], benchmark_names=["CEC2019-F01"],
        dimensions=[10, 30], runs=2, max_evals=12, population_size=5,
    )
    assert plan["counts"]["matrix_cells"] == 1
    assert plan["counts"]["total_runs"] == 2
    assert plan["matrix"][0]["dimension"] == 9
