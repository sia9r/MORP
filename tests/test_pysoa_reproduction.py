# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0

import numpy as np
import pytest

from metaheuristic_lab.research.pysoa_reproduction import (
    PYSOA_PAPER_ALGORITHM_IDS, build_reproduction_plan, _algorithm_configurations, _sample_convergence,
)


def test_full_reproduction_plan_has_all_149_benchmark_cells():
    plan = build_reproduction_plan("all")
    assert plan["expected_benchmark_cells"] == 149
    assert len(plan["chunks"]) == 52
    assert len(plan["algorithm_ids"]) == 15
    assert plan["comparator_count"] == 14
    assert plan["protocol"]["cec2017_function_count_per_dimension"] == 29
    assert len(plan["protocol"]["cec2019_dimensions"]) == 10


def test_full_reproduction_matrix_nfe_is_explicit():
    plan = build_reproduction_plan("all")
    expected_runs = len(PYSOA_PAPER_ALGORITHM_IDS) * 149 * 30
    assert expected_runs == 67050
    assert expected_runs * 15000 == 1_005_750_000


def test_all_paper_algorithms_have_explicit_serialized_parameters():
    configurations = _algorithm_configurations(30)
    assert tuple(configurations) == PYSOA_PAPER_ALGORITHM_IDS
    for algorithm_id, config in configurations.items():
        assert config["base_algorithm"] == algorithm_id
        assert config["parameters"]["population_size"] == 30
        assert config["table4_parameter_note"]


def test_pysoa_runner_applies_explicit_table4_presets():
    configurations = _algorithm_configurations(30)
    assert configurations["BPBO"]["parameters"]["finding_probability"] == 0.7
    assert configurations["HSO"]["parameters"]["initial_temperature"] == 10000.0
    assert configurations["WOA"]["parameters"]["a2_start"] == -1.0
    assert configurations["WOA"]["parameters"]["a2_end"] == -2.0
    assert configurations["HO"]["parameters"]["temperature_schedule"] == "linear"
    assert configurations["MSA"]["parameters"]["recycling_schedule"] == "linear"
    assert configurations["TS"]["parameters"]["main_stars"] == 3
    assert configurations["COVIDOA"]["parameters"]["number_of_proteins"] == 2
    assert configurations["xSCMA-ES"]["parameters"]["parents"] == 15
    assert "provisional" in configurations["GFA"]["table4_parameter_note"].lower()


def test_convergence_sampling_preserves_each_run_and_bounds_records():
    rows = []
    for nfe in range(1, 101):
        rows.append({
            "algorithm_id": "A", "function": "F1", "dimension": "10",
            "run": "1", "seed": "1", "nfe": str(nfe),
            "best_so_far": str(101 - nfe), "population_diversity": "0.1",
        })
    sampled = _sample_convergence(rows, max_evals=100, sample_count=11)
    assert len(sampled) <= 11
    assert sampled[0]["nfe"] == "1"
    assert sampled[-1]["nfe"] == "100"

