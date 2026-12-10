# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RESEARCH-TESTS-0110

from __future__ import annotations

import json
import pytest

from metaheuristic_lab.research.studies import run_research_study
from metaheuristic_lab.statistics.inference import bootstrap_mean_ci, paired_effect_size, independent_effect_size


def base_config(study_type="sensitivity"):
    return {
        "study_type": study_type,
        "algorithm": "PSO",
        "benchmark": "Sphere",
        "dimension": 2,
        "max_evals": 24,
        "population_size": 6,
        "runs": 2,
        "seed": 41,
        "workers": 1,
        "confidence": 0.95,
        "success_tolerance": 1e-8,
    }


def test_sensitivity_study_reports_parameter_groups_and_confidence_intervals(tmp_path):
    config = {**base_config(), "parameter": "social", "values": [0.0, 2.0]}
    result = run_research_study(config, tmp_path / "sensitivity")
    assert result["study_type"] == "sensitivity"
    assert result["task_count"] == 4
    assert len(result["groups"]) == 2
    assert all(group["mean_ci"]["lower"] <= group["mean_fitness"] <= group["mean_ci"]["upper"]
               for group in result["groups"])
    assert result["analysis"]["parameter"] == "social"


def test_parameter_tuning_uses_bounded_deterministic_candidate_search(tmp_path):
    config = {
        **base_config("tuning"),
        "parameter_space": {"social": [0.5, 1.0, 2.0], "cognitive": [1.0, 2.0]},
        "trials": 3,
    }
    result = run_research_study(config, tmp_path / "tuning")
    assert result["variant_count"] == 3
    assert result["task_count"] == 6
    assert result["analysis"]["best_parameters"]
    assert result["analysis"]["best_configuration"]["population_size"] == 6
    assert result["analysis"]["confirmation_recommended"] is True


def test_interaction_study_returns_full_factorial_grid_and_2x2_contrast(tmp_path):
    config = {
        **base_config("interaction"),
        "parameter_a": "cognitive", "values_a": [1.0, 2.0],
        "parameter_b": "social", "values_b": [1.0, 2.0],
    }
    result = run_research_study(config, tmp_path / "interaction")
    assert result["variant_count"] == 4
    assert result["task_count"] == 8
    assert result["analysis"]["difference_in_differences_2x2"] is not None


def test_general_ablation_adds_baseline_and_reports_paired_effects(tmp_path):
    config = {
        **base_config("ablation"),
        "variants": [
            {"id": "no_social", "parameters": {"social": 0.0}},
            {"id": "no_cognitive", "parameters": {"cognitive": 0.0}},
        ],
    }
    result = run_research_study(config, tmp_path / "ablation")
    assert result["groups"][0]["variant_id"] == "baseline"
    assert len(result["analysis"]["paired_effects"]) == 2
    assert all(item["n_pairs"] == 2 for item in result["analysis"]["paired_effects"])


def test_robustness_study_reports_seed_dispersion_and_quantiles(tmp_path):
    config = {
        **base_config("robustness"),
        "runs": 3,
        "seeds": [11, 12, 13],
        "parameters": {"social": 1.7},
    }
    result = run_research_study(config, tmp_path / "robustness")
    assert result["analysis"]["seed_count"] == 3
    assert result["analysis"]["q10_fitness"] <= result["analysis"]["q90_fitness"]
    assert result["protocol"]["seed_policy"].startswith("common seed")


def test_parallel_study_matches_sequential_seeded_objectives(tmp_path):
    config = {**base_config(), "parameter": "social", "values": [0.5, 1.5], "workers": 1}
    sequential = run_research_study(config, tmp_path / "sequential")
    parallel = run_research_study({**config, "workers": 2}, tmp_path / "parallel")
    seq = [(row["variant_id"], row["seed"], row["best_fitness"]) for row in sequential["observations"]]
    par = [(row["variant_id"], row["seed"], row["best_fitness"]) for row in parallel["observations"]]
    assert seq == par


def test_checkpoint_resume_completes_only_remaining_tasks(tmp_path):
    config = {**base_config(), "parameter": "social", "values": [0.0, 1.0, 2.0]}
    destination = tmp_path / "resumable"

    def interrupt_after_one(event):
        if event["completed_tasks"] == 1:
            raise RuntimeError("simulated interruption")

    with pytest.raises(RuntimeError, match="simulated interruption"):
        run_research_study(config, destination, progress_callback=interrupt_after_one)
    checkpoint = json.loads((destination / "checkpoint.json").read_text())
    assert checkpoint["status"] == "interrupted"
    assert checkpoint["completed_count"] == 1

    resumed = run_research_study(config, destination, resume=True)
    assert resumed["resumed"] is True
    assert resumed["task_count"] == 6
    assert len(resumed["observations"]) == 6
    assert json.loads((destination / "checkpoint.json").read_text())["status"] == "completed"


def test_checkpoint_rejects_configuration_drift(tmp_path):
    config = {**base_config(), "parameter": "social", "values": [0.0, 1.0]}
    destination = tmp_path / "drift"
    run_research_study(config, destination)
    changed = {**config, "max_evals": 25}
    with pytest.raises(ValueError, match="does not match"):
        run_research_study(changed, destination, resume=True)


def test_research_rejects_unknown_algorithm_parameters(tmp_path):
    config = {**base_config(), "parameter": "not_a_parameter", "values": [1.0, 2.0]}
    with pytest.raises(ValueError, match="unknown parameter"):
        run_research_study(config, tmp_path / "invalid")


def test_bootstrap_and_paired_effect_size_are_finite_and_reproducible():
    ci_a = bootstrap_mean_ci([1, 2, 3, 4], seed=9)
    ci_b = bootstrap_mean_ci([1, 2, 3, 4], seed=9)
    assert ci_a == ci_b
    effect = paired_effect_size([3, 4, 5], [1, 2, 3])
    assert effect["mean_difference_a_minus_b"] == pytest.approx(2.0)
    assert effect["mean_difference_ci"]["lower"] <= 2.0
    assert effect["mean_difference_ci"]["upper"] >= 2.0
    independent = independent_effect_size([1, 2, 3], [2, 3, 4])
    assert independent["mean_difference_a_minus_b"] == pytest.approx(-1.0)
    assert independent["cohen_d"] is not None



def test_research_study_enforces_aggregate_workload_limit(tmp_path):
    config = {
        **base_config(),
        "dimension": 10000,
        "max_evals": 100000,
        "parameter": "social",
        "values": [0.0, 1.0],
    }
    with pytest.raises(ValueError, match="aggregate coordinate-evaluation"):
        run_research_study(config, tmp_path / "too_large")
