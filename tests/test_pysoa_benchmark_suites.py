import sys
import types

import numpy as np
import pytest

from metaheuristic_lab.benchmarks.pysoa_classical import (
    pysoa_classical_benchmarks, pysoa_classical_manifest,
)
from metaheuristic_lab.benchmarks.pysoa_cec import (
    CEC2017_PYSOA_FUNCTION_IDS, CEC2019_OFFICIAL_DIMENSIONS,
    load_pysoa_cec2017, load_pysoa_cec2019_official, pysoa_cec_protocol_manifest,
)
from metaheuristic_lab.core.problem import ContinuousProblem


def test_pysoa_classical_suite_has_exactly_23_functions_and_paper_dimensions():
    suite = pysoa_classical_benchmarks(noise_seed=123)
    manifest = pysoa_classical_manifest()
    assert len(suite) == 23
    assert len(manifest) == 23
    assert [item["function_id"] for item in manifest] == list(range(1, 24))
    assert suite["PySOA-F01"].dimension == 30
    assert suite["PySOA-F14"].dimension == 2
    assert suite["PySOA-F15"].dimension == 4
    assert suite["PySOA-F19"].dimension == 3
    assert suite["PySOA-F20"].dimension == 6
    assert suite["PySOA-F23"].dimension == 4


def test_pysoa_classical_deterministic_functions_have_finite_midpoint_values():
    suite = pysoa_classical_benchmarks(noise_seed=7)
    for name, problem in suite.items():
        if problem.metadata["noise_model"] == "stochastic":
            continue
        lower, upper = problem.bounds()
        value = problem.evaluate((lower + upper) / 2)
        assert np.isfinite(value), name


def test_pysoa_quartic_noise_is_seed_reproducible():
    a = pysoa_classical_benchmarks(noise_seed=44)["PySOA-F07"]
    b = pysoa_classical_benchmarks(noise_seed=44)["PySOA-F07"]
    x = np.zeros(a.dimension)
    assert a.evaluate(x) == b.evaluate(x)
    assert a.metadata["noise_model"] == "stochastic"


def test_cec_protocol_records_official_cec2019_dimension_discrepancy():
    manifest = pysoa_cec_protocol_manifest()
    assert manifest["cec2017"]["article_function_count"] == 29
    assert CEC2017_PYSOA_FUNCTION_IDS == (1, *range(3, 31))
    assert CEC2019_OFFICIAL_DIMENSIONS == {1: 9, 2: 16, 3: 18, **{i: 10 for i in range(4, 11)}}
    assert "cannot be treated as official" in manifest["cec2019"]["critical_discrepancy"]


def test_cec2017_preset_excludes_withdrawn_f2(monkeypatch):
    from metaheuristic_lab.benchmarks import pysoa_cec

    fake = {}
    for fid in range(1, 31):
        name = f"CEC2017-F{fid:02d}"
        fake[name] = ContinuousProblem(
            name=name, dimension=10, lower_bound=-100, upper_bound=100,
            objective=lambda x: float(np.dot(x, x)), optimum=0,
            metadata={"function_id": fid},
        )
    monkeypatch.setattr(pysoa_cec, "load_opfunu_cec_benchmarks", lambda dimension, years: (fake, [{"status":"available"}]))
    selected, report = load_pysoa_cec2017(10)
    assert len(selected) == 29
    assert "CEC2017-F02" not in selected
    assert report["status"] == "available"
    with pytest.raises(ValueError):
        load_pysoa_cec2017(20)


def test_cec2019_official_loader_uses_per_function_dimensions_and_bounds(monkeypatch):
    from metaheuristic_lab.benchmarks import pysoa_cec

    calls = []
    def fake_loader(dimension, years, function_ids=None):
        calls.append((dimension, function_ids))
        problems = {}
        selected_ids = function_ids or tuple(CEC2019_OFFICIAL_DIMENSIONS)
        for fid in selected_ids:
            d = CEC2019_OFFICIAL_DIMENSIONS[fid]
            if d != dimension:
                continue
            lo, hi = pysoa_cec.CEC2019_OFFICIAL_BOUNDS[fid]
            name = f"CEC2019-F{fid:02d}"
            problems[name] = ContinuousProblem(
                name=name, dimension=d, lower_bound=lo, upper_bound=hi,
                objective=lambda x: float(np.dot(x, x)+1), optimum=1,
                metadata={"function_id":fid},
            )
        return problems, [{"status":"available"}]
    monkeypatch.setattr(pysoa_cec, "load_opfunu_cec_benchmarks", fake_loader)
    problems, report = load_pysoa_cec2019_official()
    assert len(problems) == 10
    assert calls == [
        (dimension, (function_id,))
        for function_id, dimension in CEC2019_OFFICIAL_DIMENSIONS.items()
    ]
    assert report["status"] == "available"
    assert problems["CEC2019-F01"].dimension == 9
    assert problems["CEC2019-F02"].dimension == 16
    assert problems["CEC2019-F03"].dimension == 18
    assert all(problem.metadata["dimension_fixed"] for problem in problems.values())


def test_pysoa_classical_is_available_as_opt_in_registry_suite():
    from metaheuristic_lab.benchmarks.registry import get_benchmark_registry, get_benchmark_suite_status

    default_registry = get_benchmark_registry(30, discover_plugins=False)
    research_registry = get_benchmark_registry(
        30, discover_plugins=False, include_pysoa_classical=True
    )
    assert len(default_registry) == 17
    assert len(research_registry) == 40
    assert "PySOA-F01" in research_registry
    assert research_registry["PySOA-F14"].dimension == 2
    suites = get_benchmark_suite_status(30, cec_years=())
    paper_suite = next(item for item in suites if item["id"] == "pysoa-classical-23")
    assert paper_suite["function_count"] == 23


def test_pysoa_f7_batch_experiment_uses_seeded_per_run_noise_stream(tmp_path):
    from metaheuristic_lab.experiments.batch import run_experiment_suite

    result = run_experiment_suite(
        algorithm_names=["RandomSearch"],
        benchmark_names=["PySOA-F07"],
        dimension=30,
        runs=2,
        max_evals=20,
        population_size=5,
        base_seed=91,
        output_dir=tmp_path / "noise-test",
    )
    import csv
    with (tmp_path / "noise-test" / "runs.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert result["total_runs"] == 2
    assert len(rows) == 2
    assert [int(row["seed"]) for row in rows] == [91, 92]
    assert all(np.isfinite(float(row["best_fitness"])) for row in rows)


def test_api_lists_pysoa_classical_only_when_explicitly_requested():
    from fastapi.testclient import TestClient
    from metaheuristic_lab.api import app

    client = TestClient(app)
    default_rows = client.get("/api/v1/benchmarks?dimension=30")
    paper_rows = client.get("/api/v1/benchmarks?dimension=30&include_pysoa_classical=true")
    assert default_rows.status_code == 200
    assert paper_rows.status_code == 200
    assert len(default_rows.json()) == 17
    assert len(paper_rows.json()) == 40
    assert any(row["id"] == "pysoa-f01" for row in paper_rows.json())


def test_fixed_dimension_pysoa_functions_are_not_duplicated_for_multiple_selected_dimensions(tmp_path):
    from metaheuristic_lab.experiments.batch import run_experiment_suite

    result = run_experiment_suite(
        algorithm_names=["RandomSearch"],
        benchmark_names=["PySOA-F14"],
        dimension=[10, 30],
        runs=1,
        max_evals=12,
        population_size=5,
        base_seed=5,
        output_dir=tmp_path / "fixed-dim-test",
    )
    assert result["total_runs"] == 1
    assert result["summary"][0]["dimension"] == 2


def test_batch_runner_preserves_fixed_cec2019_dimension(tmp_path, monkeypatch):
    from metaheuristic_lab.experiments import batch

    problem = ContinuousProblem(
        name="CEC2019-F01", dimension=9, lower_bound=-8192, upper_bound=8192,
        objective=lambda x: float(np.dot(x, x) + 1), optimum=1,
        metadata={"dimension_fixed": True, "suite": "CEC 2019"},
    )
    monkeypatch.setattr(batch, "get_benchmark_registry", lambda dimension, **kwargs: {problem.name: problem})
    result = batch.run_experiment_suite(
        algorithm_names=["RandomSearch"], benchmark_names=["CEC2019-F01"],
        dimension=[10, 30], runs=1, max_evals=12, population_size=5,
        output_dir=tmp_path / "cec-fixed-dim",
    )
    import csv
    with (tmp_path / "cec-fixed-dim" / "runs.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert result["total_runs"] == 1
    assert len(rows) == 1
    assert int(rows[0]["dimension"]) == 9


def test_opfunu_systemexit_is_isolated_as_function_diagnostic(monkeypatch):
    from metaheuristic_lab.benchmarks import opfunu_provider

    class BrokenCEC2019F10:
        def __init__(self, ndim, precompile=None):
            raise SystemExit(1)

    BrokenCEC2019F10.__module__ = "opfunu.cec_based.cec2019"
    fake_provider = types.SimpleNamespace(
        __version__="test",
        get_functions_based_classname=lambda year: [BrokenCEC2019F10],
    )
    monkeypatch.setattr(opfunu_provider, "_load_provider", lambda: fake_provider)
    monkeypatch.setattr(opfunu_provider, "_provider_distribution", lambda: ("opfunu-core", "test"))

    problems, diagnostics = opfunu_provider.load_opfunu_cec_benchmarks(
        10, years=(2019,), function_ids=(10,)
    )
    assert problems == {}
    assert diagnostics[0]["status"] == "no_compatible_functions"
    assert diagnostics[0]["skipped_count"] == 1
    assert "SystemExit" in diagnostics[0]["skipped_functions"][0]["reason"]


def test_opfunu_function_filter_does_not_instantiate_other_functions(monkeypatch):
    from metaheuristic_lab.benchmarks import opfunu_provider

    constructed = []

    class CEC2019F01:
        def __init__(self, ndim, precompile=None):
            constructed.append(("F01", ndim))
            raise AssertionError("F01 should not be constructed")

    class CEC2019F10:
        def __init__(self, ndim, precompile=None):
            constructed.append(("F10", ndim))
            self.lb = -100.0
            self.ub = 100.0
            self.f_global = 1.0
            self.x_global = np.zeros(ndim)
        def evaluate(self, x):
            return 1.0

    CEC2019F01.__module__ = "opfunu.cec_based.cec2019"
    CEC2019F10.__module__ = "opfunu.cec_based.cec2019"
    fake_provider = types.SimpleNamespace(
        __version__="test",
        get_functions_based_classname=lambda year: [CEC2019F01, CEC2019F10],
    )
    monkeypatch.setattr(opfunu_provider, "_load_provider", lambda: fake_provider)
    monkeypatch.setattr(opfunu_provider, "_provider_distribution", lambda: ("opfunu-core", "test"))
    problems, diagnostics = opfunu_provider.load_opfunu_cec_benchmarks(
        10, years=(2019,), function_ids=(10,)
    )
    assert list(problems) == ["CEC2019-F10"]
    assert constructed == [("F10", 10)]
    assert diagnostics[0]["function_count"] == 1
