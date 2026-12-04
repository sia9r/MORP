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


def test_benchmarks():
    response = client.get("/api/v1/benchmarks?dimension=10")
    assert response.status_code == 200
    assert len(response.json()) == 5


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
