# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PARALLEL-TESTS-0110

from __future__ import annotations

import csv

from metaheuristic_lab.experiments.batch import run_experiment_suite


def _run(tmp_path, workers):
    destination = tmp_path / f"workers_{workers}"
    return run_experiment_suite(
        algorithm_names=["PSO", "DE"],
        benchmark_names=["Sphere"],
        dimension=2,
        runs=3,
        max_evals=30,
        population_size=6,
        base_seed=101,
        output_dir=destination,
        workers=workers,
    )


def test_parallel_batch_preserves_deterministic_seeded_results(tmp_path):
    sequential = _run(tmp_path, 1)
    parallel = _run(tmp_path, 2)
    assert sequential["total_runs"] == parallel["total_runs"] == 6
    with (tmp_path / "workers_1" / "runs.csv").open(encoding="utf-8-sig") as handle:
        serial_rows = list(csv.DictReader(handle))
    with (tmp_path / "workers_2" / "runs.csv").open(encoding="utf-8-sig") as handle:
        parallel_rows = list(csv.DictReader(handle))
    serial_values = [(row["algorithm_id"], row["seed"], row["best_fitness"]) for row in serial_rows]
    parallel_values = [(row["algorithm_id"], row["seed"], row["best_fitness"]) for row in parallel_rows]
    assert serial_values == parallel_values


def test_parallel_batch_rejects_out_of_range_worker_count(tmp_path):
    import pytest
    with pytest.raises(ValueError, match="workers"):
        run_experiment_suite(
            algorithm_names=["RandomSearch"], benchmark_names=["Sphere"],
            dimension=2, runs=1, max_evals=5, population_size=4,
            output_dir=tmp_path / "invalid", workers=17,
        )



def test_batch_runner_rejects_excessive_aggregate_nfe(tmp_path):
    import pytest
    with pytest.raises(ValueError, match="aggregate-NFE"):
        run_experiment_suite(
            algorithm_names=["PSO", "DE"],
            benchmark_names=["Sphere"],
            dimension=2,
            runs=1000,
            max_evals=100000,
            population_size=6,
            output_dir=tmp_path / "too_many_evaluations",
            workers=2,
        )
