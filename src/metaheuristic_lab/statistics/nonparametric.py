# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-3A6421D23C266B68

from __future__ import annotations

import numpy as np
from scipy.stats import friedmanchisquare, rankdata, wilcoxon


def holm_adjust(p_values: list[float] | np.ndarray) -> list[float]:
    """Apply Holm's step-down family-wise error correction."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or p.size < 1 or not np.all(np.isfinite(p)):
        raise ValueError("p-values must be a non-empty 1-D array of finite values")
    if np.any((p < 0) | (p > 1)):
        raise ValueError("p-values must be in [0, 1]")

    count = len(p)
    order = np.argsort(p)
    adjusted_sorted = np.minimum(
        1.0,
        np.maximum.accumulate((count - np.arange(count)) * p[order]),
    )
    adjusted = np.empty(count, dtype=float)
    adjusted[order] = adjusted_sorted
    return adjusted.tolist()


def wilcoxon_paired(
    a: list[float] | np.ndarray,
    b: list[float] | np.ndarray,
    alternative: str = "two-sided",
) -> dict[str, float | int | str]:
    """Paired Wilcoxon signed-rank test with transparent zero handling and effect size.

    Differences are defined as A - B. Positive rank-biserial values therefore
    indicate that A tends to have larger (worse for minimization) objective values.
    Exact zero differences are excluded from signed ranks, matching SciPy's
    default ``zero_method='wilcox'`` behaviour, but remain part of the paired n.
    """
    if alternative not in {"two-sided", "greater", "less"}:
        raise ValueError("alternative must be 'two-sided', 'greater' or 'less'")
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    if x.ndim != 1 or x.shape != y.shape or x.size < 2:
        raise ValueError("paired 1-D arrays of equal length >= 2 required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("finite data required")

    differences = x - y
    nonzero = differences != 0
    nonzero_differences = differences[nonzero]
    n_nonzero = int(nonzero_differences.size)
    n_zero = int(x.size - n_nonzero)
    if n_nonzero == 0:
        return {
            "n": int(x.size),
            "n_nonzero": 0,
            "n_zero": n_zero,
            "statistic": 0.0,
            "p_value": 1.0,
            "rank_biserial": 0.0,
            "rank_sum_positive": 0.0,
            "rank_sum_negative": 0.0,
            "alternative": alternative,
            "zero_method": "wilcox",
        }

    ranks = rankdata(np.abs(nonzero_differences), method="average")
    positive = float(ranks[nonzero_differences > 0].sum())
    negative = float(ranks[nonzero_differences < 0].sum())
    result = wilcoxon(
        x, y, alternative=alternative, method="auto", zero_method="wilcox"
    )
    return {
        "n": int(x.size),
        "n_nonzero": n_nonzero,
        "n_zero": n_zero,
        "statistic": float(result.statistic),
        "p_value": float(result.pvalue),
        "rank_biserial": (positive - negative) / (positive + negative),
        "rank_sum_positive": positive,
        "rank_sum_negative": negative,
        "alternative": alternative,
        "zero_method": "wilcox",
    }


def friedman_test(*samples: list[float] | np.ndarray) -> dict[str, float | int]:
    """Friedman test for three or more related treatments across common blocks.

    Kendall's W is reported as the omnibus effect size: chi-square divided by
    n_blocks * (n_treatments - 1). The statistic uses SciPy's tie correction.
    """
    arrays = [np.asarray(sample, dtype=float) for sample in samples]
    if len(arrays) < 3 or any(array.ndim != 1 for array in arrays):
        raise ValueError("Friedman requires 3+ 1-D related samples")
    if len({array.size for array in arrays}) != 1 or arrays[0].size < 2:
        raise ValueError("equal sample lengths >= 2 required")
    if any(not np.all(np.isfinite(array)) for array in arrays):
        raise ValueError("finite data required")

    result = friedmanchisquare(*arrays)
    statistic = float(result.statistic)
    n_blocks = int(arrays[0].size)
    n_treatments = len(arrays)
    kendall_w = statistic / (n_blocks * (n_treatments - 1))
    return {
        "n_blocks": n_blocks,
        "n_treatments": n_treatments,
        "degrees_of_freedom": n_treatments - 1,
        "statistic": statistic,
        "p_value": float(result.pvalue),
        "kendall_w": float(np.clip(kendall_w, 0.0, 1.0)),
    }
