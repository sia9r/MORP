# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RESEARCH-API-TESTS-0110

from fastapi.testclient import TestClient

from metaheuristic_lab.api import app

client = TestClient(app)


def test_research_sensitivity_api_archives_provenance(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    response = client.post("/api/v1/research/studies", json={
        "study_id": "123456abcdef",
        "study_type": "sensitivity",
        "algorithm": "PSO",
        "benchmark": "Sphere",
        "dimension": 2,
        "max_evals": 24,
        "population_size": 6,
        "runs": 2,
        "seed": 3,
        "parameter": "social",
        "values": [0, 2],
    })
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["study_id"] == "123456abcdef"
    assert payload["result"]["task_count"] == 4
    assert payload["artifact_manifest"]["file_count"] >= 3
    study_id = payload["study_id"]
    detail = client.get(f"/api/v1/research/studies/{study_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "completed"
    assert detail.json()["integrity"]["integrity_valid"] is True


def test_research_api_supports_checkpoint_resume_and_rejects_unknown_parameter(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    invalid = client.post("/api/v1/research/studies", json={
        "study_type": "sensitivity",
        "algorithm": "PSO",
        "benchmark": "Sphere",
        "dimension": 2,
        "max_evals": 24,
        "population_size": 6,
        "runs": 2,
        "seed": 3,
        "parameter": "unknown",
        "values": [0, 2],
    })
    assert invalid.status_code == 422



def test_research_resume_endpoint_continues_saved_checkpoint(tmp_path, monkeypatch):
    import json
    import metaheuristic_lab.api as api_module
    from metaheuristic_lab.research.studies import run_research_study

    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    study_id = "abc123def456"
    config = {
        "study_type": "sensitivity",
        "algorithm": "PSO",
        "benchmark": "Sphere",
        "dimension": 2,
        "max_evals": 24,
        "population_size": 6,
        "runs": 2,
        "seed": 3,
        "workers": 1,
        "confidence": 0.95,
        "success_tolerance": 1e-8,
        "parameter": "social",
        "values": [0, 2],
    }
    destination = tmp_path / "results" / "research" / study_id
    destination.mkdir(parents=True)
    (destination / "study_config.json").write_text(json.dumps(config), encoding="utf-8")

    def interrupt(event):
        if event["completed_tasks"] == 1:
            raise RuntimeError("interrupt for API resume test")

    import pytest
    with pytest.raises(RuntimeError):
        run_research_study(config, destination, progress_callback=interrupt)

    checkpoint_state = client.get(f"/api/v1/research/studies/{study_id}")
    assert checkpoint_state.status_code == 200
    assert checkpoint_state.json()["status"] == "interrupted"
    assert checkpoint_state.json()["completed_tasks"] == 1

    response = client.post(f"/api/v1/research/studies/{study_id}/resume")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["result"]["task_count"] == 4
    assert payload["artifact_manifest"]["file_count"] >= 3
