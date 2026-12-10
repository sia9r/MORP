# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-TEST-MO-QUALITY-INDICATORS-0100

import numpy as np
import pytest

from metaheuristic_lab.statistics.multiobjective import (
    additive_epsilon_indicator,
    coverage,
    evaluate_pareto_quality,
    generational_distance,
    hypervolume,
    inverted_generational_distance,
    nondominated_front,
    spacing,
)


def test_nondominated_front_removes_dominated_and_duplicate_points():
    result = nondominated_front([[1, 5], [3, 2], [4, 6], [1, 5]])
    assert result.tolist() == [[1.0, 5.0], [3.0, 2.0]]


def test_two_objective_hypervolume_is_exact():
    result = hypervolume([[1, 5], [3, 2], [4, 6]], [5, 10])
    assert result["value"] == pytest.approx(26.0)
    assert result["method"] == "exact_2d"
    assert result["standard_error"] == 0


def test_one_objective_hypervolume_is_exact():
    assert hypervolume([[2], [3]], [7])["value"] == pytest.approx(5.0)


def test_monte_carlo_hypervolume_is_seed_reproducible():
    first = hypervolume([[1, 1, 1]], [2, 2, 2], seed=9, samples=5000)
    second = hypervolume([[1, 1, 1]], [2, 2, 2], seed=9, samples=5000)
    assert first == second
    assert first["value"] == pytest.approx(1.0)
    assert first["method"] == "monte_carlo"
    assert first["standard_error"] == 0


def test_hypervolume_requires_strictly_worse_reference_point():
    with pytest.raises(ValueError, match="strictly worse"):
        hypervolume([[1, 2], [2, 1]], [2, 3])


def test_reference_front_indicators_and_coverage():
    approximation = [[1, 5], [3, 2]]
    reference = [[1, 5], [2, 3], [3, 2]]
    assert generational_distance(approximation, reference) == pytest.approx(0.0)
    assert inverted_generational_distance(approximation, reference) > 0
    assert additive_epsilon_indicator(approximation, reference) == pytest.approx(1.0)
    assert coverage(approximation, reference) == pytest.approx(2 / 3)
    assert spacing(approximation) == pytest.approx(0.0)


def test_quality_bundle_omits_indicators_without_reference_data():
    result = evaluate_pareto_quality([[1, 4], [2, 2]])
    assert "hypervolume" not in result
    assert "generational_distance" not in result
    assert result["nondominated_points"] == 2


def test_quality_bundle_reports_available_reference_indicators():
    result = evaluate_pareto_quality(
        [[1, 5], [3, 2]], reference_point=[5, 10],
        reference_front=[[1, 5], [2, 3], [3, 2]],
    )
    assert result["hypervolume"]["value"] == pytest.approx(26.0)
    assert result["inverted_generational_distance"] > 0


@pytest.mark.parametrize("bad", [[], [[1, float("nan")]], [[1, 2], [3]]])
def test_front_validation_rejects_empty_nonfinite_and_ragged_inputs(bad):
    with pytest.raises((ValueError, TypeError)):
        nondominated_front(bad)


def test_fronts_must_have_matching_objective_dimensions():
    with pytest.raises(ValueError, match="same number"):
        generational_distance([[1, 2]], [[1, 2, 3]])
