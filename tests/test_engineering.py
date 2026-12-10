# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-TESTS-0100

from __future__ import annotations

import math
import pytest

from metaheuristic_lab.engineering.registry import get_engineering_registry
from metaheuristic_lab.engineering.custom import CustomEngineeringProblem, normalize_custom_definition
from metaheuristic_lab.engineering.solver import solve_engineering_problem
from metaheuristic_lab.engineering.multiobjective import run_nsga2


def test_builtin_engineering_catalog_is_executable_and_unique():
    problems = get_engineering_registry(discover_plugins=False).list()
    assert len(problems) == 13
    assert len({problem.id for problem in problems}) == 13
    assert all(problem.metadata()["is_executable"] for problem in problems)


@pytest.mark.parametrize("problem_id", [
    "pressure_vessel", "tension_compression_spring", "welded_beam",
    "three_bar_truss", "cantilever_beam", "speed_reducer",
    "gear_train_design", "tubular_column", "i_beam_design",
    "multi_disc_clutch_brake", "piston_lever_design",
    "economic_load_dispatch_3unit", "economic_load_dispatch_3unit_valve_point",
])
def test_every_builtin_problem_evaluates_finite_objective_and_constraints(problem_id):
    problem = get_engineering_registry(discover_plugins=False).get(problem_id)
    midpoint = {
        variable.name: variable.repair((variable.lower + variable.upper) / 2)
        for variable in problem.variables
    }
    result = problem.evaluate(midpoint)
    assert math.isfinite(result.objective)
    assert set(result.constraint_values) == {item.name for item in problem.constraints}
    assert math.isfinite(result.total_violation)
    assert result.objectives


def test_pressure_vessel_reference_design_reproduces_published_cost_scale():
    problem = get_engineering_registry(discover_plugins=False).get("pressure_vessel")
    result = problem.evaluate({
        "Ts": 0.8125, "Th": 0.4375, "R": 42.0984456, "L": 176.6365958,
    })
    assert result.feasible
    assert result.objective == pytest.approx(6059.7143, rel=2e-5)


def test_welded_beam_reference_design_reproduces_published_cost_scale():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    result = problem.evaluate({
        "h": 0.20573, "l": 3.47049, "t": 9.03662, "b": 0.20573,
    })
    assert result.feasible
    assert result.objective == pytest.approx(1.72485, rel=2e-4)


def test_pressure_vessel_discrete_thickness_repair():
    problem = get_engineering_registry(discover_plugins=False).get("pressure_vessel")
    repaired = problem.repair_variables({"Ts": 0.83, "Th": 0.42, "R": 40, "L": 150})
    assert repaired["Ts"] == pytest.approx(0.8125)
    assert repaired["Th"] == pytest.approx(0.4375)


def test_constraint_spec_supports_ge_and_equality_senses():
    from metaheuristic_lab.engineering.base import ConstraintSpec
    assert ConstraintSpec("minimum", "ge", scale=2).violation(1.0) == 0
    assert ConstraintSpec("minimum", "ge", scale=2).violation(-2.0) == pytest.approx(1.0)
    assert ConstraintSpec("balance", "eq", scale=4).violation(2.0) == pytest.approx(0.5)


def test_constraint_senses_and_scales_are_respected():
    problem = get_engineering_registry(discover_plugins=False).get("pressure_vessel")
    evaluation = problem.evaluate({"Ts": 0.8125, "Th": 0.4375, "R": 42.0, "L": 180.0})
    assert evaluation.normalized_violations["maximum_length"] == 0
    assert evaluation.normalized_violations["required_volume"] == 0


def test_welded_beam_exposes_two_objectives_for_pareto_search():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    x = {"h": 0.2, "l": 3.5, "t": 9.0, "b": 0.25}
    evaluation = problem.evaluate(x)
    assert set(evaluation.objectives) == {"fabrication_cost", "tip_deflection"}
    assert evaluation.objectives["fabrication_cost"] > 0
    assert evaluation.objectives["tip_deflection"] > 0


def test_single_objective_solver_uses_shared_optimizer_and_returns_original_constraints():
    problem = get_engineering_registry(discover_plugins=False).get("cantilever_beam")
    result = solve_engineering_problem(
        problem, algorithm_name="PSO", seed=17, max_evals=80,
        population_size=10, penalty_method="adaptive",
    )
    assert result["nfe"] == 80
    assert result["problem_id"] == "cantilever_beam"
    assert set(result["constraint_values"]) == {"tip_deflection"}
    assert result["total_violation"] >= 0
    assert "global optimality" in result["scientific_note"]


def test_nsga2_returns_nondominated_engineering_designs():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    result = run_nsga2(problem, seed=9, population_size=12, max_evals=36)
    assert result["algorithm"] == "NSGA-II"
    assert result["nfe"] == 36
    assert result["front_size"] >= 1
    assert set(result["pareto_front"][0]["objectives"]) == {
        "fabrication_cost", "tip_deflection"
    }


def test_nsga2_final_front_contains_no_feasible_dominated_pair():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    result = run_nsga2(problem, seed=14, population_size=16, max_evals=48)
    points = result["pareto_front"]
    for i, a in enumerate(points):
        if not a["feasible"]:
            continue
        for b in points[i + 1:]:
            if not b["feasible"]:
                continue
            av = list(a["objectives"].values())
            bv = list(b["objectives"].values())
            assert not (all(x <= y for x, y in zip(av, bv)) and any(x < y for x, y in zip(av, bv)))
            assert not (all(y <= x for x, y in zip(av, bv)) and any(y < x for x, y in zip(av, bv)))


def test_custom_problem_expression_engine_and_discrete_variable():
    definition = normalize_custom_definition({
        "name": "Custom Cantilever",
        "variables": [
            {"name": "width", "lower": 1, "upper": 10, "kind": "integer"},
            {"name": "height", "lower": 1, "upper": 20, "kind": "real"},
        ],
        "objective": "width * height",
        "constraints": [
            {"name": "area_min", "expression": "25 - width * height", "sense": "le", "scale": 25}
        ],
    })
    problem = CustomEngineeringProblem(definition)
    result = problem.evaluate({"width": 4.7, "height": 8})
    assert result.decision_variables["width"] == 5
    assert result.objective == 40
    assert result.feasible


@pytest.mark.parametrize("expression", [
    "__import__('os').system('echo unsafe')",
    "x.real",
    "[x for x in (1, 2)]",
    "open('file')",
])
def test_custom_expression_rejects_non_math_python(expression):
    with pytest.raises(ValueError):
        normalize_custom_definition({
            "name": "Unsafe Formula",
            "variables": [{"name": "x", "lower": 1, "upper": 2}],
            "objective": expression,
        })


def test_custom_multiobjective_definition_is_supported():
    definition = normalize_custom_definition({
        "name": "Two Objective Test",
        "variables": [{"name": "x", "lower": 0, "upper": 1}],
        "objectives": [
            {"name": "min_x", "expression": "x"},
            {"name": "min_one_minus_x", "expression": "1-x"},
        ],
    })
    problem = CustomEngineeringProblem(definition)
    assert len(problem.evaluate({"x": 0.3}).objectives) == 2



def test_gear_train_design_matches_exhaustive_discrete_reference():
    problem = get_engineering_registry(discover_plugins=False).get("gear_train_design")
    design = problem.metadata()["reference_best"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert result.objective == pytest.approx(2.7008571488865134e-12, rel=1e-12)
    assert result.objective == pytest.approx(
        problem.metadata()["reference_best"]["objective"], rel=1e-12
    )
    assert all(variable.kind == "integer" for variable in problem.variables)


def test_tubular_column_analytical_active_constraint_reference_is_feasible():
    problem = get_engineering_registry(discover_plugins=False).get("tubular_column")
    design = problem.metadata()["reference_best"]["design"]
    result = problem.evaluate(design)
    assert result.feasible
    assert result.objective == pytest.approx(26.499496891514767, rel=1e-10)
    assert set(result.constraint_values) == {
        "yield_stress", "buckling_stress", "minimum_diameter",
        "maximum_diameter", "minimum_thickness", "maximum_thickness",
    }
    assert abs(result.constraint_values["yield_stress"]) < 1e-8
    assert abs(result.constraint_values["buckling_stress"]) < 1e-8



def test_gear_train_reference_is_global_over_the_complete_integer_domain():
    import numpy as np

    problem = get_engineering_registry(discover_plugins=False).get("gear_train_design")
    pair_products = np.asarray(
        [left * right for left in range(12, 61) for right in range(12, 61)],
        dtype=float,
    )
    target = 1.0 / 6.931
    best = math.inf
    for numerator in pair_products:
        best = min(best, float(np.min((target - numerator / pair_products) ** 2)))
    assert best == pytest.approx(problem.reference_best_objective, rel=1e-12)


def test_nsga2_accepts_zero_mutation_probability_without_replacing_default():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    result = run_nsga2(
        problem, seed=3, population_size=8, max_evals=16, mutation_probability=0.0
    )
    assert result["nfe"] == 16


def test_nsga2_rejects_non_positive_distribution_indices():
    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    with pytest.raises(ValueError, match="eta_c and eta_m"):
        run_nsga2(problem, population_size=8, max_evals=16, eta_c=0)


def test_nsga2_binary_operator_preserves_binary_domain():
    from metaheuristic_lab.engineering.base import DesignVariable, EngineeringProblem

    class BinaryTradeoff(EngineeringProblem):
        id = "binary_tradeoff_test"
        name = "Binary trade-off test"
        variables = (
            DesignVariable("a", 0, 1, "binary"),
            DesignVariable("b", 0, 1, "binary"),
            DesignVariable("c", 0, 1, "binary"),
        )
        constraints = ()
        objective_name = "ones"
        objective_labels = ("ones", "zeros")

        def objective(self, x):
            return sum(x.values())

        def objective_values(self, x):
            total = sum(x.values())
            return {"ones": total, "zeros": 3 - total}

        def constraint_values(self, x):
            return {}

    result = run_nsga2(BinaryTradeoff(), seed=31, population_size=8, max_evals=40)
    assert result["nfe"] == 40
    assert result["front_size"] >= 1
    for item in result["pareto_front"]:
        assert all(value in {0.0, 1.0} for value in item["decision_variables"].values())


def test_nsga2_constraint_domination_prioritizes_feasibility_and_violation():
    from metaheuristic_lab.engineering.multiobjective import _dominates

    problem = get_engineering_registry(discover_plugins=False).get("welded_beam")
    feasible = problem.evaluate({
        "h": 0.20573, "l": 3.47049, "t": 9.03662, "b": 0.20573,
    })
    infeasible_a = problem.evaluate({"h": 0.5, "l": 1.0, "t": 1.0, "b": 0.1})
    infeasible_b = problem.evaluate({"h": 1.5, "l": 9.0, "t": 9.0, "b": 0.1})
    assert feasible.feasible
    assert not infeasible_a.feasible and not infeasible_b.feasible
    assert _dominates(feasible, infeasible_a)
    assert not _dominates(infeasible_a, feasible)
    if infeasible_a.total_violation != infeasible_b.total_violation:
        better = min((infeasible_a, infeasible_b), key=lambda item: item.total_violation)
        worse = max((infeasible_a, infeasible_b), key=lambda item: item.total_violation)
        assert _dominates(better, worse)
