# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-V014-TESTS

from __future__ import annotations

import math

import pytest

from metaheuristic_lab.engineering.benchmark_audit import run_engineering_catalog_audit
from metaheuristic_lab.engineering.registry import get_engineering_registry
from metaheuristic_lab.engineering.multiobjective import run_nsga2


@pytest.fixture(scope="module")
def registry():
    return get_engineering_registry(discover_plugins=False)


def test_v014_adds_five_executable_engineering_formulations(registry):
    expected = {
        "i_beam_design",
        "multi_disc_clutch_brake",
        "piston_lever_design",
        "economic_load_dispatch_3unit",
        "economic_load_dispatch_3unit_valve_point",
    }
    assert expected <= {problem.id for problem in registry.list()}
    assert len(registry.list()) == 13


def test_i_beam_published_feasible_point_and_multiobjective_contract(registry):
    problem = registry.get("i_beam_design")
    design = problem.metadata()["reference_feasible_design"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert result.objective == pytest.approx(0.013074677786, rel=1e-9)
    assert set(result.objectives) == {
        "vertical_deflection", "cross_sectional_area",
    }
    assert result.objectives["cross_sectional_area"] <= 300.0


def test_multi_disc_clutch_brake_reference_mass_and_stopping_time(registry):
    problem = registry.get("multi_disc_clutch_brake")
    design = problem.metadata()["reference_best"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert result.objective == pytest.approx(0.2352424579008037, rel=1e-12)
    assert result.decision_variables["Z"] == 2
    assert result.objectives["stopping_time"] == pytest.approx(14.4713229437, rel=1e-9)


def test_piston_lever_reference_design_is_feasible(registry):
    problem = registry.get("piston_lever_design")
    design = problem.metadata()["reference_best"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert result.objective == pytest.approx(8.412698348490734, rel=1e-10)
    assert result.constraint_values["piston_geometry"] <= 1e-10


def test_three_unit_economic_dispatch_reproduces_kkt_reference(registry):
    problem = registry.get("economic_load_dispatch_3unit")
    design = problem.metadata()["reference_best"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert sum(result.decision_variables.values()) == pytest.approx(850.0, abs=1e-7)
    assert result.objective == pytest.approx(8194.3561212702, rel=1e-10)


def test_valve_point_eld_is_nonconvex_extension_and_has_no_false_optimum(registry):
    smooth = registry.get("economic_load_dispatch_3unit")
    valve = registry.get("economic_load_dispatch_3unit_valve_point")
    design = smooth.metadata()["reference_best"]["design"]
    smooth_cost = smooth.evaluate(design).objective
    valve_cost = valve.evaluate(design).objective
    assert math.isfinite(valve_cost)
    assert valve_cost >= smooth_cost
    assert valve.metadata()["reference_best"] is None
    assert valve.evaluate(design).feasible


def test_i_beam_can_be_run_through_existing_nsga2_engine(registry):
    problem = registry.get("i_beam_design")
    result = run_nsga2(problem, seed=140, population_size=8, max_evals=24)
    assert result["algorithm"] == "NSGA-II"
    assert result["nfe"] == 24
    assert result["front_size"] >= 1
    assert set(result["pareto_front"][0]["objectives"]) == {
        "vertical_deflection", "cross_sectional_area",
    }


def test_engineering_catalog_audit_passes_all_builtin_models():
    report = run_engineering_catalog_audit()
    assert report["status"] == "passed"
    assert report["summary"]["problem_count"] == 13
    assert report["summary"]["failed_checks"] == 0
    assert report["summary"]["reference_design_count"] >= 7



def test_engineering_audit_writer_emits_verifiable_provenance(tmp_path):
    from metaheuristic_lab.engineering.benchmark_audit import write_engineering_audit
    from metaheuristic_lab.provenance import verify_manifest

    report = run_engineering_catalog_audit()
    json_path, markdown_path, manifest_path = write_engineering_audit(report, tmp_path)
    assert json_path.is_file()
    assert markdown_path.is_file()
    assert manifest_path.is_file()
    verified = verify_manifest(tmp_path)
    assert verified["integrity_valid"] is True
    assert verified["manifest"]["project"]["version"] == "0.19.0"
