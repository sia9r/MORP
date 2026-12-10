# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-INFERENCE-0110

from __future__ import annotations

import math
import numpy as np


def bootstrap_mean_ci(
    values: list[float] | np.ndarray,
    *,
    confidence: float = 0.95,
    n_resamples: int = 2000,
    seed: int = 2026,
) -> dict[str, float | int]:
    """Percentile bootstrap interval for a sample mean."""
    sample = np.asarray(values, dtype=float)
    if sample.ndim != 1 or sample.size < 1 or not np.all(np.isfinite(sample)):
        raise ValueError("values must be a non-empty finite one-dimensional sample")
    if not 0 < confidence < 1 or n_resamples < 100:
        raise ValueError("confidence must be in (0, 1) and n_resamples >= 100")
    if sample.size == 1:
        lower = upper = float(sample[0])
    else:
        rng = np.random.default_rng(seed)
        indices = rng.integers(0, sample.size, size=(n_resamples, sample.size))
        means = sample[indices].mean(axis=1)
        alpha = (1.0 - confidence) / 2.0
        lower, upper = np.quantile(means, [alpha, 1.0 - alpha]).tolist()
    return {
        "n": int(sample.size),
        "confidence": float(confidence),
        "lower": float(lower),
        "upper": float(upper),
    }


def paired_effect_size(
    a: list[float] | np.ndarray,
    b: list[float] | np.ndarray,
    *,
    confidence: float = 0.95,
    n_resamples: int = 2000,
    seed: int = 2026,
) -> dict[str, float | int | dict[str, float | int]]:
    """Paired mean difference (a-b), Cohen's dz, Hedges correction and bootstrap CI."""
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    if x.ndim != 1 or x.shape != y.shape or x.size < 2:
        raise ValueError("paired samples of equal length >= 2 are required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("paired samples must be finite")
    difference = x - y
    mean_difference = float(np.mean(difference))
    sd_difference = float(np.std(difference, ddof=1))
    cohen_dz = mean_difference / sd_difference if sd_difference > 0 else (
        0.0 if mean_difference == 0 else None
    )
    correction = 1.0 - 3.0 / max(4.0 * x.size - 5.0, 1.0)
    hedges_g = cohen_dz * correction if cohen_dz is not None else None
    ci = bootstrap_mean_ci(
        difference, confidence=confidence, n_resamples=n_resamples, seed=seed
    )
    return {
        "n_pairs": int(x.size),
        "mean_difference_a_minus_b": mean_difference,
        "sd_paired_difference": sd_difference,
        "cohen_dz": None if cohen_dz is None else float(cohen_dz),
        "hedges_gz": None if hedges_g is None else float(hedges_g),
        "mean_difference_ci": ci,
    }


def independent_effect_size(
    a: list[float] | np.ndarray,
    b: list[float] | np.ndarray,
) -> dict[str, float | int]:
    """Pooled-SD Cohen's d and small-sample corrected Hedges' g for independent samples."""
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or x.size < 2 or y.size < 2:
        raise ValueError("independent samples must each contain at least two observations")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("samples must be finite")
    dof = x.size + y.size - 2
    pooled_variance = (
        (x.size - 1) * np.var(x, ddof=1) + (y.size - 1) * np.var(y, ddof=1)
    ) / dof
    pooled_sd = math.sqrt(float(pooled_variance))
    difference = float(np.mean(x) - np.mean(y))
    d = difference / pooled_sd if pooled_sd > 0 else (0.0 if difference == 0 else None)
    correction = 1.0 - 3.0 / max(4.0 * dof - 1.0, 1.0)
    return {
        "n_a": int(x.size),
        "n_b": int(y.size),
        "mean_difference_a_minus_b": difference,
        "pooled_sd": pooled_sd,
        "cohen_d": None if d is None else float(d),
        "hedges_g": None if d is None else float(d * correction),
    }
