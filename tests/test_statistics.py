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


def test_friedman():
    result = friedman_test([1, 2, 3, 4], [2, 3, 4, 5], [4, 5, 6, 7])
    assert result["n_treatments"] == 3


def test_holm():
    adjusted = holm_adjust([0.03, 0.001, 0.02])
    assert len(adjusted) == 3
    assert all(0 <= value <= 1 for value in adjusted)


def test_holm_rejects_non_finite_values():
    with pytest.raises(ValueError, match="finite"):
        holm_adjust([0.01, float("nan")])
