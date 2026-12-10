# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-EXPERIMENT-PRESETS-TESTS-V019-0001

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

import metaheuristic_lab.api as api_module
from metaheuristic_lab.experiments.presets import ExperimentPresetStore


@pytest.fixture
def store(tmp_path):
    return ExperimentPresetStore(tmp_path)


def _config(**overrides):
    payload = {
        "algorithms": ["RandomSearch"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "dimensions": [2],
        "runs": 1,
        "max_evals": 12,
        "population_size": 4,
        "seed": 2026,
        "experiment_name": "saved_workflow",
        "success_tolerance": 1e-8,
    }
    payload.update(overrides)
    return payload


def test_store_create_list_update_delete_and_persist(store):
    created = store.create(
        name="Baseline", description="Initial protocol", tags=["baseline", "CEC"],
        config=_config(),
    )
    assert len(created["id"]) == 12
    assert created["schema_version"] == "1.0"
    assert store.get(created["id"])["config"]["algorithms"] == ["RandomSearch"]

    updated = store.update(
        created["id"], name="Baseline v2", description="Updated protocol",
        tags=["baseline"], config=_config(runs=2),
    )
    assert updated["name"] == "Baseline v2"
    assert updated["config"]["runs"] == 2
    assert ExperimentPresetStore(store.project_root).get(created["id"])["name"] == "Baseline v2"
    assert store.delete(created["id"]) is True
    assert store.get(created["id"]) is None
    assert store.delete(created["id"]) is False


def test_store_rejects_duplicate_names_and_non_finite_config(store):
    store.create(name="Baseline", description="", tags=[], config=_config())
    with pytest.raises(ValueError, match="already exists"):
        store.create(name="baseline", description="", tags=[], config=_config())
    with pytest.raises(ValueError, match="finite JSON"):
        store.create(
            name="Bad", description="", tags=[],
            config={"bad": float("nan")},
        )


def test_store_rejects_invalid_ids_and_bounds_tag_count(store):
    with pytest.raises(ValueError, match="Invalid workflow ID"):
        store.get("../../secrets")
    with pytest.raises(ValueError, match="At most 12 tags"):
        store.create(name="Too many tags", description="", tags=[str(i) for i in range(13)], config=_config())


def test_api_workflow_preset_lifecycle_and_execution_validation(tmp_path, monkeypatch):
    monkeypatch.setattr(api_module, "preset_store", ExperimentPresetStore(tmp_path))
    client = TestClient(api_module.app)
    payload = {
        "name": "API baseline",
        "description": "A reusable smoke-test protocol",
        "tags": ["smoke", "baseline"],
        "config": _config(),
    }
    created = client.post("/api/v1/experiments/presets", json=payload)
    assert created.status_code == 201, created.text
    preset = created.json()
    preset_id = preset["id"]

    listed = client.get("/api/v1/experiments/presets")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == preset_id
    fetched = client.get(f"/api/v1/experiments/presets/{preset_id}")
    assert fetched.status_code == 200
    assert fetched.json()["config"]["benchmarks"] == ["Sphere"]

    updated_payload = {**payload, "name": "API baseline revised", "config": _config(runs=2)}
    updated = client.put(f"/api/v1/experiments/presets/{preset_id}", json=updated_payload)
    assert updated.status_code == 200
    assert updated.json()["name"] == "API baseline revised"
    assert updated.json()["config"]["runs"] == 2

    invalid_payload = {**payload, "name": "Invalid", "config": _config(algorithms=["missing-algorithm"])}
    invalid = client.post("/api/v1/experiments/presets", json=invalid_payload)
    assert invalid.status_code == 422

    deleted = client.delete(f"/api/v1/experiments/presets/{preset_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/experiments/presets/{preset_id}").status_code == 404
