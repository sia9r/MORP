# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-694698CD43103EFB

from __future__ import annotations

import numpy as np


def normalized_population_diversity(
    population: np.ndarray,
    lower_bound: np.ndarray | float,
    upper_bound: np.ndarray | float,
) -> float:
    """Mean distance to the population centroid in normalized search coordinates.

    Coordinates are scaled to [0, 1] using the problem bounds. The reported
    scalar is mean Euclidean distance to the centroid divided by sqrt(D).
    It is a descriptive spread indicator, not a convergence or quality metric.
    """
    points = np.asarray(population, dtype=float)
    if points.ndim != 2 or points.shape[0] < 2:
        return 0.0
    lower = np.asarray(lower_bound, dtype=float)
    upper = np.asarray(upper_bound, dtype=float)
    span = np.maximum(upper - lower, np.finfo(float).eps)
    scaled = (points - lower) / span
    centroid = np.mean(scaled, axis=0)
    distances = np.linalg.norm(scaled - centroid, axis=1)
    value = float(np.mean(distances) / np.sqrt(points.shape[1]))
    return float(np.clip(value, 0.0, 0.5))
