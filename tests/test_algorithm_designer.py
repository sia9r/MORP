# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-E9E4B9865945F081

import csv
import json

import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.algorithms.catalog import (
    ALGORITHM_CATALOG,
    algorithm_record,
    normalize_parameters,
)
from metaheuristic_lab.algorithms.profiles import AlgorithmProfileStore
from metaheuristic_lab.api import app
from metaheuristic_lab.experiments.batch import run_experiment_suite


def test_builtin_algorithm_catalog_contains_formulations_and_pseudocode():
    assert set(ALGORITHM_CATALOG) == {"RandomSearch", "PSO", "DE", "GWO", "WOA", "ABC", "GA", "SA", "HSO", "BPBO", "DMOA", "SO", "HO", "MSA", "POA", "GFA", "KLA", "TS", "COVIDOA", "xSCMA-ES", "PySOA"}
    for name in ALGORITHM_CATALOG:
        record = algorithm_record(name)
        assert record["equation"]
        assert record["update_rule"]
        assert record["pseudocode"]
        assert record["complexity"]
        assert record["is_custom"] is False


def test_pso_parameter_schema_and_relationship_validation():
    values = normalize_parameters("PSO", {
        "population_size": 24,
        "inertia_start": 0.8,
        "inertia_end": 0.3,
        "cognitive": 1.7,
        "social": 2.2,
    })
    assert values["population_size"] == 24
    assert values["inertia_start"] == pytest.approx(0.8)
    with pytest.raises(ValueError, match="inertia_end"):
        normalize_parameters("PSO", {"inertia_start": 0.4, "inertia_end": 0.8})


def test_de_parameter_schema_rejects_invalid_values():
    with pytest.raises(ValueError, match="population_size"):
        normalize_parameters("DE", {"population_size": 3})
    with pytest.raises(ValueError, match="crossover_rate"):
        normalize_parameters("DE", {"crossover_rate": 1.5})


def test_profile_store_create_update_delete_and_persist(tmp_path):
    store = AlgorithmProfileStore(tmp_path)
    created = store.create(
        "PSO Exploratory",
        "PSO",
        {"population_size": 18, "inertia_start": 0.95, "inertia_end": 0.35},
    )
    assert created["is_custom"] is True
    assert created["parameters"][0]["value"] == 18
    assert store.get(created["id"])["name"] == "PSO Exploratory"

    updated = store.update(
        created["id"],
        "PSO Conservative",
        {"population_size": 22, "inertia_start": 0.75, "inertia_end": 0.25},
    )
    assert updated["name"] == "PSO Conservative"
    assert updated["parameters"][0]["value"] == 22

    loaded_json = json.loads(store.path.read_text(encoding="utf-8"))
    assert loaded_json[0]["id"] == created["id"]
    assert store.delete(created["id"]) is True
    assert store.list() == []


def test_profile_store_rejects_unsupported_algorithm_and_duplicate_name(tmp_path):
    store = AlgorithmProfileStore(tmp_path)
    with pytest.raises(ValueError, match="does not expose"):
        store.create("Unknown Variant", "NotARealAlgorithm", {})
    store.create("First Profile", "PSO", {})
    with pytest.raises(ValueError, match="already exists"):
        store.create("first profile", "DE", {})


def test_profile_backed_experiment_uses_custom_parameters_and_records_snapshot(tmp_path):
    profile_id = "profile-abcdef123456"
    configurations = {
        profile_id: {
            "name": "PSO Tiny Population",
            "base_algorithm": "PSO",
            "parameters": {
                "population_size": 6,
                "inertia_start": 0.8,
                "inertia_end": 0.3,
                "cognitive": 1.5,
                "social": 1.8,
            },
        }
    }
    output = tmp_path / "profile_experiment"
    result = run_experiment_suite(
        algorithm_names=[profile_id],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=1,
        max_evals=20,
        population_size=30,
        base_seed=12,
        output_dir=output,
        algorithm_configurations=configurations,
    )
    assert result["total_runs"] == 1
    assert result["summary"][0]["algorithm"] == "PSO Tiny Population"
    with (output / "runs.csv").open(encoding="utf-8-sig", newline="") as handle:
        row = next(csv.DictReader(handle))
    assert row["algorithm_id"] == profile_id
    assert row["base_algorithm"] == "PSO"
    params = json.loads(row["algorithm_parameters"])
    assert params["population_size"] == 6
    assert params["inertia_start"] == pytest.approx(0.8)
    config = json.loads((output / "experiment_config.json").read_text(encoding="utf-8"))
    assert config["algorithm_configurations"][profile_id]["name"] == "PSO Tiny Population"


def test_api_profile_crud_and_algorithm_list(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module

    monkeypatch.setattr(api_module, "profile_store", AlgorithmProfileStore(tmp_path))
    client = TestClient(app)

    listing = client.get("/api/v1/algorithms")
    assert listing.status_code == 200
    assert {item["id"] for item in listing.json()} >= {"RandomSearch", "PSO", "DE"}

    created = client.post("/api/v1/algorithm-profiles", json={
        "name": "DE Lower Crossover",
        "base_algorithm": "DE",
        "parameters": {"population_size": 12, "differential_weight": 0.6, "crossover_rate": 0.55},
    })
    assert created.status_code == 201
    profile = created.json()
    assert profile["is_custom"] is True
    assert profile["base_algorithm"] == "DE"

    invalid = client.post("/api/v1/algorithm-profiles", json={
        "name": "Bad DE",
        "base_algorithm": "DE",
        "parameters": {"population_size": 2},
    })
    assert invalid.status_code == 422

    update = client.put(f"/api/v1/algorithm-profiles/{profile['id']}", json={
        "name": "DE Updated",
        "parameters": {"crossover_rate": 0.7},
    })
    assert update.status_code == 200
    assert update.json()["name"] == "DE Updated"

    delete = client.delete(f"/api/v1/algorithm-profiles/{profile['id']}")
    assert delete.status_code == 200
    assert delete.json()["deleted"] is True


def test_cross_platform_launcher_has_one_click_entry_points():
    from metaheuristic_lab import launcher

    assert launcher.PROJECT_ROOT.name == "MORP"
    assert (launcher.PROJECT_ROOT / "apps/web/package.json").is_file()
    assert (launcher.PROJECT_ROOT / "Start MORP.bat").is_file()
    assert (launcher.PROJECT_ROOT / "Start MORP.command").is_file()
    assert (launcher.PROJECT_ROOT / "start_morp.sh").is_file()



def test_pysoa_reproduction_has_python_only_cross_platform_entrypoints():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    bootstrap = root / "scripts" / "run_pysoa_reproduction.py"
    assert bootstrap.is_file()
    windows = (root / "Run PySOA Reproduction.bat").read_text(encoding="utf-8")
    macos = (root / "Run PySOA Reproduction.command").read_text(encoding="utf-8")
    assert "scripts\\run_pysoa_reproduction.py" in windows
    assert "scripts/run_pysoa_reproduction.py" in macos
    assert "Start MORP" not in windows
    assert "Start MORP" not in macos
    assert "pysoa_reproduction_full" in (root / "scripts" / "run_pysoa_reproduction.py").read_text(encoding="utf-8")
    assert "pysoa_reproduction_smoke" in (root / "scripts" / "run_pysoa_reproduction.py").read_text(encoding="utf-8")


def test_api_can_run_a_saved_profile_and_snapshot_its_parameters(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module

    store = AlgorithmProfileStore(tmp_path)
    profile = store.create(
        "API PSO Profile",
        "PSO",
        {"population_size": 5, "inertia_start": 0.85, "inertia_end": 0.25},
    )
    monkeypatch.setattr(api_module, "profile_store", store)
    monkeypatch.setattr(api_module, "ROOT", tmp_path)
    client = TestClient(app)

    response = client.post("/api/v1/experiments/run", json={
        "algorithms": [profile["id"]],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 16,
        "population_size": 30,
        "seed": 77,
        "experiment_name": "api_profile_test",
        "success_tolerance": 1e-8,
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"][0]["algorithm"] == "API PSO Profile"
    run_csv = tmp_path / "results" / "api_profile_test" / "runs.csv"
    with run_csv.open(encoding="utf-8-sig", newline="") as handle:
        row = next(csv.DictReader(handle))
    params = json.loads(row["algorithm_parameters"])
    assert params["population_size"] == 5
    assert params["inertia_start"] == pytest.approx(0.85)


@pytest.mark.parametrize("algorithm,parameters", [
    ("GWO", {"population_size": 9}),
    ("WOA", {"population_size": 9, "spiral_constant": 1.2}),
    ("ABC", {"population_size": 9, "abandonment_limit": 40}),
    ("GA", {"population_size": 9, "crossover_rate": 0.8, "mutation_rate": 0.1}),
    ("SA", {"initial_temperature": 2.0, "cooling_rate": 0.99, "step_scale": 0.2}),
])
def test_new_algorithm_profiles_are_validated_and_persisted(tmp_path, algorithm, parameters):
    store = AlgorithmProfileStore(tmp_path)
    profile = store.create(f"{algorithm} Profile", algorithm, parameters)
    assert profile["base_algorithm"] == algorithm
    assert profile["is_custom"] is True
    assert {item["key"] for item in profile["parameters"]} >= set(parameters)
