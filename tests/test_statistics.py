# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-45A4A57B3384F079

import pytest

from metaheuristic_lab.statistics.nonparametric import (
    friedman_test,
    holm_adjust,
    wilcoxon_paired,
)


def test_wilcoxon():
    result = wilcoxon_paired([1, 2, 3, 4, 5], [2, 3, 4, 5, 6])
    assert 0 <= result["p_value"] <= 1
    assert result["n"] == 5
    assert result["n_nonzero"] == 5
    assert result["n_zero"] == 0
    assert result["rank_biserial"] == -1.0


def test_friedman():
    result = friedman_test([1, 2, 3, 4], [2, 3, 4, 5], [4, 5, 6, 7])
    assert result["n_treatments"] == 3
    assert result["n_blocks"] == 4
    assert result["degrees_of_freedom"] == 2
    assert 0 <= result["kendall_w"] <= 1


def test_holm():
    adjusted = holm_adjust([0.03, 0.001, 0.02])
    assert len(adjusted) == 3
    assert all(0 <= value <= 1 for value in adjusted)


def test_holm_rejects_non_finite_values():
    with pytest.raises(ValueError, match="finite"):
        holm_adjust([0.01, float("nan")])


def test_wilcoxon_reports_zero_pairs_separately():
    result = wilcoxon_paired([1, 2, 3, 4], [1, 3, 3, 5])
    assert result["n"] == 4
    assert result["n_zero"] == 2
    assert result["n_nonzero"] == 2
    assert result["zero_method"] == "wilcox"


def test_wilcoxon_all_tied_pairs_is_neutral():
    result = wilcoxon_paired([1, 2, 3], [1, 2, 3])
    assert result["p_value"] == 1.0
    assert result["rank_biserial"] == 0.0
    assert result["n_nonzero"] == 0


def test_friedman_kendall_w_matches_chi_square_scaling():
    result = friedman_test([1, 2, 3], [2, 3, 4], [3, 4, 5])
    expected = result["statistic"] / (result["n_blocks"] * (result["n_treatments"] - 1))
    assert result["kendall_w"] == pytest.approx(expected)
