# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-API-TESTS-0100

from fastapi.testclient import TestClient
from metaheuristic_lab.api import app

client = TestClient(app)


def test_engineering_catalog_endpoint():
    response = client.get("/api/v1/engineering/problems")
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) >= 6
    assert {row["id"] for row in rows} >= {
        "pressure_vessel", "tension_compression_spring", "welded_beam",
        "three_bar_truss", "cantilever_beam", "speed_reducer",
        "i_beam_design", "multi_disc_clutch_brake", "piston_lever_design",
        "economic_load_dispatch_3unit", "economic_load_dispatch_3unit_valve_point",
    }


def test_engineering_problem_detail_endpoint():
    response = client.get("/api/v1/engineering/problems/welded_beam")
    assert response.status_code == 200
    assert response.json()["problem_type"] == "multiobjective"


def test_engineering_single_solve_endpoint_archives_result():
    response = client.post("/api/v1/engineering/solve", json={
        "problem_id": "cantilever_beam",
        "algorithm": "PSO",
        "seed": 22,
        "max_evals": 40,
        "population_size": 8,
        "penalty_method": "static",
        "penalty_factor": 1000,
    })
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["nfe"] == 40
    assert result["artifact_id"]
    assert result["artifact_manifest"]["artifact"]["file_count"] == 1


def test_engineering_nsga2_endpoint():
    response = client.post("/api/v1/engineering/multiobjective/run", json={
        "problem_id": "welded_beam",
        "seed": 7,
        "max_evals": 20,
        "population_size": 8,
    })
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["algorithm"] == "NSGA-II"
    assert result["nfe"] == 20
    assert result["front_size"] >= 1


def test_engineering_custom_problem_endpoint_and_safe_store(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    response = client.post("/api/v1/engineering/custom-problems", json={
        "problem": {
            "name": "API Custom Problem",
            "variables": [{"name": "x", "lower": 0, "upper": 10}],
            "objective": "x*x",
            "constraints": [{"name": "cap", "expression": "x-5", "sense": "le"}],
        }
    })
    assert response.status_code == 201, response.text
    assert response.json()["id"] == "custom_api_custom_problem"
    listed = client.get("/api/v1/engineering/custom-problems")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == "custom_api_custom_problem"



def test_engineering_catalog_endpoint_is_v014():
    response = client.get("/api/v1/engineering/catalog")
    assert response.status_code == 200
    payload = response.json()
    assert payload["release"] == "0.18.0"
    assert len(payload["problems"]) == 13


def test_unified_multiobjective_route_and_quality_indicators():
    run = client.post("/api/v1/optimization/multiobjective/run", json={
        "problem_id": "welded_beam",
        "seed": 11,
        "max_evals": 24,
        "population_size": 8,
        "mutation_probability": 0.0,
    })
    assert run.status_code == 200, run.text
    result = run.json()
    assert result["algorithm"] == "NSGA-II"
    assert result["nfe"] == 24

    metrics = client.post("/api/v1/optimization/multiobjective/metrics", json={
        "approximation": [[1, 5], [3, 2]],
        "reference_point": [5, 10],
        "reference_front": [[1, 5], [2, 3], [3, 2]],
    })
    assert metrics.status_code == 200, metrics.text
    payload = metrics.json()
    assert payload["hypervolume"]["value"] == 26.0
    assert payload["additive_epsilon"] == 1.0


def test_multiobjective_run_can_attach_explicit_hypervolume_reference():
    response = client.post("/api/v1/optimization/multiobjective/run", json={
        "problem_id": "welded_beam",
        "seed": 4,
        "max_evals": 24,
        "population_size": 8,
        "reference_point": [1000000, 1000000],
    })
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["quality_indicators"]["objective_order"] == [
        "fabrication_cost", "tip_deflection"
    ]
    assert result["quality_indicators"]["hypervolume"]["method"] == "exact_2d"
