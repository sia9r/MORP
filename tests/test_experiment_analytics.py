# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-99F1C6446FDBE628

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.statistics.analytics import analyze_experiment_directory
from metaheuristic_lab.core.diversity import normalized_population_diversity


def test_normalized_population_diversity_is_bounded_and_zero_for_identical_points():
    import numpy as np

    identical = np.full((5, 3), 0.5)
    assert normalized_population_diversity(identical, 0.0, 1.0) == pytest.approx(0.0)

    spread = np.asarray([
        [0.0, 0.0],
        [1.0, 1.0],
        [0.0, 1.0],
        [1.0, 0.0],
    ])
    value = normalized_population_diversity(spread, 0.0, 1.0)
    assert 0.0 < value <= 0.5


def test_optimizer_traces_include_diversity_for_population_methods(tmp_path):
    import csv

    output = tmp_path / "diversity_trace"
    run_experiment_suite(
        algorithm_names=["PSO", "DE", "RandomSearch"],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=2,
        max_evals=32,
        population_size=6,
        base_seed=100,
        output_dir=output,
    )
    with (output / "convergence.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    for algorithm in ["PSO", "DE"]:
        values = [
            float(row["population_diversity"])
            for row in rows
            if row["algorithm_id"] == algorithm and row["population_diversity"]
        ]
        assert values
        assert all(0.0 <= value <= 0.5 for value in values)
    random_values = [
        row["population_diversity"]
        for row in rows
        if row["algorithm_id"] == "RandomSearch"
    ]
    assert random_values and all(value == "" for value in random_values)


def test_analytics_generates_ranks_paired_tests_and_convergence_curves(tmp_path):
    output = tmp_path / "analytics_case"
    run_experiment_suite(
        algorithm_names=["PSO", "DE", "RandomSearch"],
        benchmark_names=["Sphere", "Rastrigin"],
        dimension=2,
        runs=4,
        max_evals=40,
        population_size=6,
        base_seed=55,
        output_dir=output,
    )
    payload = analyze_experiment_directory(output)

    assert len(payload["summary"]) == 6
    assert len(payload["overall_ranking"]) == 3
    assert len(payload["benchmark_ranks"]) == 6
    assert len(payload["friedman"]) == 2
    assert len(payload["pairwise"]) == 6
    assert all(item["p_value_holm"] is not None for item in payload["pairwise"])
    assert all("mean_ci" in item and item["mean_ci"]["lower"] <= item["mean_fitness"] <= item["mean_ci"]["upper"]
               for item in payload["summary"])
    assert all("hedges_gz" in item and "mean_difference_ci" in item for item in payload["pairwise"])
    assert payload["curves"]
    assert all(len(curve["points"]) == 40 for curve in payload["curves"])

    pso_curve = next(curve for curve in payload["curves"] if curve["algorithm_id"] == "PSO")
    random_curve = next(curve for curve in payload["curves"] if curve["algorithm_id"] == "RandomSearch")
    assert pso_curve["diversity_available"] is True
    assert random_curve["diversity_available"] is False
    assert (output / "analytics.json").is_file()
    assert (output / "analysis_report.md").is_file()
    report_text = (output / "analysis_report.md").read_text(encoding="utf-8")
    assert "95% bootstrap CI" in report_text
    assert "95% CI (A−B)" in report_text
    from metaheuristic_lab.provenance import verify_manifest
    provenance = verify_manifest(output)
    assert provenance["integrity_valid"] is True
    assert "analytics.json" in {item["path"] for item in provenance["manifest"]["files"]}


def test_analytics_rejects_missing_or_empty_run_data(tmp_path):
    (tmp_path / "runs.csv").write_text("algorithm,function\n", encoding="utf-8")
    (tmp_path / "convergence.csv").write_text("algorithm,function,nfe,best_so_far\n", encoding="utf-8")
    (tmp_path / "experiment_config.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="no run-level"):
        analyze_experiment_directory(tmp_path)


def test_analytics_endpoint_requires_completed_job_and_returns_analysis(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module

    output = tmp_path / "results" / "sample_job"
    run_experiment_suite(
        algorithm_names=["PSO", "DE", "RandomSearch"],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=3,
        max_evals=28,
        population_size=6,
        base_seed=8,
        output_dir=output,
    )

    class FakeJobs:
        results_root = tmp_path / "results"

        def get(self, job_id):
            return {
                "job_id": job_id,
                "status": "completed",
                "output_dir": str(output),
                "experiment_name": "sample_job",
            }

    monkeypatch.setattr(api_module, "job_manager", FakeJobs())
    client = TestClient(api_module.app)
    response = client.get("/api/v1/analytics/jobs/abc123")
    assert response.status_code == 200
    assert response.json()["experiment_name"] == "sample_job"
    assert (output / "analytics.json").is_file()


def test_pso_ablation_endpoint_builds_controlled_four_variant_design(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module

    captured = {}

    class FakeJobs:
        def start(self, config):
            captured.update(config)
            return {"job_id": "ablation123", "status": "queued"}

    monkeypatch.setattr(api_module, "job_manager", FakeJobs())
    client = TestClient(api_module.app)
    response = client.post("/api/v1/experiments/ablation", json={
        "experiment_name": "component_test",
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 3,
        "max_evals": 40,
        "population_size": 8,
        "seed": 10,
        "inertia_start": 0.8,
        "inertia_end": 0.3,
        "cognitive": 1.7,
        "social": 2.1,
    })
    assert response.status_code == 202
    assert len(captured["algorithms"]) == 4
    configs = captured["algorithm_configurations"]
    assert configs["pso_ablation_no_inertia"]["parameters"]["inertia_start"] == 0.0
    assert configs["pso_ablation_no_cognitive"]["parameters"]["cognitive"] == 0.0
    assert configs["pso_ablation_no_social"]["parameters"]["social"] == 0.0
    assert configs["pso_ablation_baseline"]["parameters"]["population_size"] == 8
    assert captured["experiment_metadata"]["controlled_protocol"]["same_seed_sequence_for_every_variant_and_benchmark"] is True


def test_ablation_requires_at_least_two_runs_and_valid_inertia_relationship(monkeypatch):
    import metaheuristic_lab.api as api_module

    class FakeJobs:
        def start(self, config):
            return {"job_id": "x", "status": "queued"}

    monkeypatch.setattr(api_module, "job_manager", FakeJobs())
    client = TestClient(api_module.app)

    too_few = client.post("/api/v1/experiments/ablation", json={
        "benchmarks": ["Sphere"], "runs": 1, "dimension": 2,
    })
    assert too_few.status_code == 422

    invalid_inertia = client.post("/api/v1/experiments/ablation", json={
        "benchmarks": ["Sphere"], "runs": 2, "dimension": 2,
        "inertia_start": 0.2, "inertia_end": 0.5,
    })
    assert invalid_inertia.status_code == 422

    no_update_budget = client.post("/api/v1/experiments/ablation", json={
        "benchmarks": ["Sphere"],
        "runs": 2,
        "dimension": 2,
        "population_size": 10,
        "max_evals": 10,
    })
    assert no_update_budget.status_code == 422


def test_ablation_design_is_archived_with_experiment_outputs(tmp_path):
    design = {
        "study_type": "pso_component_ablation",
        "variants": [{"id": "baseline"}, {"id": "no_social"}],
        "controlled_protocol": {"same_seed_sequence_for_every_variant_and_benchmark": True},
    }
    output = tmp_path / "ablation_archive"
    result = run_experiment_suite(
        algorithm_names=["pso_ablation_baseline", "pso_ablation_no_social"],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=2,
        max_evals=20,
        population_size=5,
        base_seed=5,
        output_dir=output,
        algorithm_configurations={
            "pso_ablation_baseline": {
                "name": "PSO — Baseline",
                "base_algorithm": "PSO",
                "parameters": {"population_size": 5, "inertia_start": 0.9, "inertia_end": 0.4,
                               "cognitive": 2.0, "social": 2.0},
            },
            "pso_ablation_no_social": {
                "name": "PSO — No social",
                "base_algorithm": "PSO",
                "parameters": {"population_size": 5, "inertia_start": 0.9, "inertia_end": 0.4,
                               "cognitive": 2.0, "social": 0.0},
            },
        },
        experiment_metadata=design,
    )
    assert "ablation_design.json" in result["files"]
    saved = json.loads((output / "ablation_design.json").read_text(encoding="utf-8"))
    assert saved["study_type"] == "pso_component_ablation"


def test_holm_api_returns_adjusted_p_values():
    from fastapi.testclient import TestClient
    from metaheuristic_lab.api import app

    client = TestClient(app)
    response = client.post("/api/v1/statistics/holm", json={"p_values": [0.01, 0.04, 0.03]})
    assert response.status_code == 200
    assert response.json()["method"] == "Holm"
    adjusted = response.json()["adjusted_p_values"]
    assert adjusted == pytest.approx([0.03, 0.06, 0.06])

    invalid = client.post("/api/v1/statistics/holm", json={"p_values": [0.01, 1.2]})
    assert invalid.status_code == 422



def test_background_ablation_job_completes_and_archives_analysis_inputs(tmp_path):
    import time
    from metaheuristic_lab.experiments.jobs import ExperimentJobManager

    manager = ExperimentJobManager(tmp_path)
    variants = {
        "pso_ablation_baseline": {
            "name": "PSO — Baseline", "base_algorithm": "PSO",
            "parameters": {"population_size": 5, "inertia_start": 0.9, "inertia_end": 0.4,
                           "cognitive": 2.0, "social": 2.0},
        },
        "pso_ablation_no_inertia": {
            "name": "PSO — No inertia", "base_algorithm": "PSO",
            "parameters": {"population_size": 5, "inertia_start": 0.0, "inertia_end": 0.0,
                           "cognitive": 2.0, "social": 2.0},
        },
        "pso_ablation_no_cognitive": {
            "name": "PSO — No cognitive", "base_algorithm": "PSO",
            "parameters": {"population_size": 5, "inertia_start": 0.9, "inertia_end": 0.4,
                           "cognitive": 0.0, "social": 2.0},
        },
        "pso_ablation_no_social": {
            "name": "PSO — No social", "base_algorithm": "PSO",
            "parameters": {"population_size": 5, "inertia_start": 0.9, "inertia_end": 0.4,
                           "cognitive": 2.0, "social": 0.0},
        },
    }
    design = {
        "study_type": "pso_component_ablation",
        "variants": [{"id": key} for key in variants],
        "controlled_protocol": {"same_seed_sequence_for_every_variant_and_benchmark": True},
    }
    config = {
        "experiment_name": "background_ablation",
        "algorithms": list(variants),
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 2,
        "max_evals": 20,
        "population_size": 5,
        "seed": 30,
        "success_tolerance": 1e-8,
        "algorithm_configurations": variants,
        "experiment_metadata": design,
        "study_type": "pso_component_ablation",
    }
    state = manager.start(config)
    deadline = time.time() + 10
    latest = state
    while time.time() < deadline:
        latest = manager.get(state["job_id"])
        if latest and latest["status"] in {"completed", "failed"}:
            break
        time.sleep(0.02)

    assert latest["status"] == "completed", latest.get("error")
    output = Path(latest["output_dir"])
    assert (output / "ablation_design.json").is_file()
    assert (output / "convergence.csv").is_file()
    payload = analyze_experiment_directory(output)
    assert payload["study_type"] == "pso_component_ablation"
    assert len(payload["overall_ranking"]) == 4
    report = (output / "analysis_report.md").read_text(encoding="utf-8")
    assert "PSO component-ablation design" in report
    assert "pso_ablation_no_inertia" in report



def test_analytics_accepts_legacy_convergence_without_diversity_column(tmp_path):
    import csv

    output = tmp_path / "legacy_experiment"
    run_experiment_suite(
        algorithm_names=["PSO", "RandomSearch"],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=2,
        max_evals=24,
        population_size=5,
        base_seed=12,
        output_dir=output,
    )
    path = output / "convergence.csv"
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    fields = [field for field in rows[0] if field != "population_diversity"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows({key: value for key, value in row.items() if key in fields} for row in rows)

    payload = analyze_experiment_directory(output)
    assert payload["curves"]
    assert all(curve["diversity_available"] is False for curve in payload["curves"])



def test_pso_ablation_can_use_a_saved_parameter_profile(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module
    from metaheuristic_lab.algorithms.profiles import AlgorithmProfileStore

    store = AlgorithmProfileStore(tmp_path)
    profile = store.create(
        "PSO Ablation Base",
        "PSO",
        {"population_size": 7, "inertia_start": 0.75, "inertia_end": 0.25,
         "cognitive": 1.4, "social": 2.3},
    )
    captured = {}

    class FakeJobs:
        def start(self, config):
            captured.update(config)
            return {"job_id": "profile_ablation", "status": "queued"}

    monkeypatch.setattr(api_module, "profile_store", store)
    monkeypatch.setattr(api_module, "job_manager", FakeJobs())
    client = TestClient(api_module.app)
    response = client.post("/api/v1/experiments/ablation", json={
        "experiment_name": "profile_ablation",
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 2,
        "max_evals": 30,
        "profile_id": profile["id"],
    })
    assert response.status_code == 202
    assert captured["population_size"] == 7
    assert captured["algorithm_configurations"]["pso_ablation_baseline"]["parameters"]["inertia_start"] == pytest.approx(0.75)
    assert captured["experiment_metadata"]["source_profile_id"] == profile["id"]
