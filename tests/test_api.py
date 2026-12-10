# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-F892FC7A3F94DCB7

import time

from fastapi.testclient import TestClient

from metaheuristic_lab.api import app


client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["version"] == "0.20.0"


def test_benchmarks():
    response = client.get("/api/v1/benchmarks?dimension=10")
    assert response.status_code == 200
    assert len(response.json()) == 17


def test_background_experiment_api_and_download():
    payload = {
        "algorithms": ["RandomSearch"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 12,
        "population_size": 4,
        "seed": 13,
        "experiment_name": "api_job_test",
        "workers": 2,
    }
    created = client.post("/api/v1/experiments/jobs", json=payload)
    assert created.status_code == 202
    job_id = created.json()["job_id"]
    deadline = time.time() + 15
    latest = created.json()

    while time.time() < deadline:
        response = client.get(f"/api/v1/experiments/jobs/{job_id}")
        assert response.status_code == 200
        latest = response.json()
        if latest["status"] in {"completed", "failed"}:
            break
        time.sleep(0.05)

    assert latest["status"] == "completed", latest.get("error")
    downloaded = client.get(f"/api/v1/experiments/jobs/{job_id}/files/runs.csv")
    assert downloaded.status_code == 200
    assert "best_fitness" in downloaded.text
    config_download = client.get(f"/api/v1/experiments/jobs/{job_id}/files/experiment_config.json")
    assert config_download.status_code == 200
    assert config_download.json()["workers"] == 2
    provenance_download = client.get(
        f"/api/v1/experiments/jobs/{job_id}/files/provenance.json"
    )
    assert provenance_download.status_code == 200
    verification = client.get(f"/api/v1/provenance/jobs/{job_id}")
    assert verification.status_code == 200
    assert verification.json()["integrity_valid"] is True


def test_background_job_rejects_unknown_and_duplicate_selections():
    unknown = client.post("/api/v1/experiments/jobs", json={
        "algorithms": ["NotAnAlgorithm"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 10,
        "population_size": 4,
        "seed": 1,
        "experiment_name": "invalid_job",
    })
    assert unknown.status_code == 422

    duplicate = client.post("/api/v1/experiments/jobs", json={
        "algorithms": ["PSO", "PSO"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 10,
        "population_size": 4,
        "seed": 1,
        "experiment_name": "duplicate_job",
    })
    assert duplicate.status_code == 422


def test_project_provenance_endpoint_returns_live_fingerprint():
    response = client.get("/api/v1/provenance/project")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "live_snapshot_unsigned"
    assert len(payload["manifest"]["artifact"]["merkle_root"]) == 64


def test_plugin_status_endpoint_and_algorithm_catalog():
    algorithms = client.get("/api/v1/algorithms")
    assert algorithms.status_code == 200
    assert {item["id"] for item in algorithms.json()} >= {
        "RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA"
    }
    plugins = client.get("/api/v1/plugins")
    assert plugins.status_code == 200
    payload = plugins.json()
    assert payload["entry_point_groups"] == {
        "algorithms": "morp.algorithms",
        "benchmarks": "morp.benchmarks",
        "engineering": "morp.engineering",
    }
    assert len(payload["benchmark_suites"]) == 12
    assert sum(item["id"].startswith("cec-") for item in payload["benchmark_suites"]) == 11


def test_api_enforces_algorithm_specific_minimum_population():
    response = client.post("/api/v1/experiments/run", json={
        "algorithms": ["GWO"],
        "benchmarks": ["Sphere"],
        "dimension": 3,
        "runs": 1,
        "max_evals": 20,
        "population_size": 2,
        "seed": 12,
        "experiment_name": "invalid_gwo_population",
    })
    assert response.status_code == 422
    assert "population_size >= 3" in response.json()["detail"]


def test_plugin_manager_inventory_exposes_engineering_group_and_safe_controls():
    payload = client.get("/api/v1/plugins").json()
    assert "plugins" in payload
    assert "engineering_plugins" in payload
    assert payload["entry_point_groups"]["engineering"] == "morp.engineering"
    assert payload["management"]["install_supported"] is False
    assert payload["management"]["policy_storage"] == "results/plugin_policy.json"
