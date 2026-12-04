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
) -> dict[str, float | int]:
    """Paired Wilcoxon signed-rank test with signed rank-biserial effect size."""
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    if x.ndim != 1 or x.shape != y.shape or x.size < 2:
        raise ValueError("paired 1-D arrays of equal length >= 2 required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("finite data required")

    differences = x - y
    nonzero = differences != 0
    if not np.any(nonzero):
        return {
            "n": int(x.size),
            "statistic": 0.0,
            "p_value": 1.0,
            "rank_biserial": 0.0,
        }

    ranks = rankdata(np.abs(differences[nonzero]))
    positive = float(ranks[differences[nonzero] > 0].sum())
    negative = float(ranks[differences[nonzero] < 0].sum())
    result = wilcoxon(x, y, alternative=alternative, method="auto")
    return {
        "n": int(x.size),
        "statistic": float(result.statistic),
        "p_value": float(result.pvalue),
        "rank_biserial": (positive - negative) / (positive + negative),
    }


def friedman_test(*samples: list[float] | np.ndarray) -> dict[str, float | int]:
    """Friedman test for three or more related treatments across common blocks."""
    arrays = [np.asarray(sample, dtype=float) for sample in samples]
    if len(arrays) < 3 or any(array.ndim != 1 for array in arrays):
        raise ValueError("Friedman requires 3+ 1-D related samples")
    if len({array.size for array in arrays}) != 1 or arrays[0].size < 2:
        raise ValueError("equal sample lengths >= 2 required")
    if any(not np.all(np.isfinite(array)) for array in arrays):
        raise ValueError("finite data required")

    result = friedmanchisquare(*arrays)
    return {
        "n_blocks": int(arrays[0].size),
        "n_treatments": len(arrays),
        "statistic": float(result.statistic),
        "p_value": float(result.pvalue),
    }
