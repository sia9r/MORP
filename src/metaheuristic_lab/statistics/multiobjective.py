# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-MO-QUALITY-INDICATORS-0100

"""Quality indicators for minimization Pareto fronts.

All indicators operate on objective-space values (not decision variables).  The
hypervolume reference point must be strictly worse than every supplied point.
For dimensions >= 3, hypervolume is estimated with seeded Monte Carlo sampling;
the estimate and its binomial standard error are both returned.
"""
from __future__ import annotations

from typing import Any, Sequence
import numpy as np


def _front(values: Sequence[Sequence[float]] | np.ndarray, name: str) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or array.shape[0] < 1 or array.shape[1] < 1:
        raise ValueError(f"{name} must be a non-empty 2-D objective matrix")
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values")
    return array


def nondominated_front(values: Sequence[Sequence[float]] | np.ndarray) -> np.ndarray:
    """Return unique nondominated rows for minimization, preserving stable order."""
    points = _front(values, "front")
    keep: list[np.ndarray] = []
    for index, point in enumerate(points):
        dominated = False
        for other_index, other in enumerate(points):
            if index == other_index:
                continue
            if np.all(other <= point) and np.any(other < point):
                dominated = True
                break
        if not dominated and not any(np.array_equal(point, item) for item in keep):
            keep.append(point.copy())
    return np.asarray(keep, dtype=float)


def hypervolume(
    values: Sequence[Sequence[float]] | np.ndarray,
    reference_point: Sequence[float],
    *, seed: int = 2026, samples: int = 100_000,
) -> dict[str, Any]:
    """Compute exact 1-D/2-D or Monte-Carlo >=3-D dominated hypervolume."""
    points = nondominated_front(values)
    reference = np.asarray(reference_point, dtype=float)
    if reference.shape != (points.shape[1],) or not np.all(np.isfinite(reference)):
        raise ValueError("reference_point must be a finite vector matching objective count")
    if np.any(points >= reference):
        raise ValueError("reference_point must be strictly worse than every front point")
    if points.shape[1] == 1:
        return {
            "value": float(reference[0] - np.min(points[:, 0])),
            "method": "exact",
            "standard_error": 0.0,
        }
    if points.shape[1] == 2:
        ordered = points[np.argsort(points[:, 0], kind="stable")]
        area = 0.0
        for index, point in enumerate(ordered):
            next_x = ordered[index + 1, 0] if index + 1 < len(ordered) else reference[0]
            area += max(0.0, next_x - point[0]) * (reference[1] - point[1])
        return {"value": float(area), "method": "exact_2d", "standard_error": 0.0}
    if samples < 1_000 or samples > 2_000_000:
        raise ValueError("samples must be between 1000 and 2000000 for Monte Carlo hypervolume")
    lower = np.min(points, axis=0)
    widths = reference - lower
    box_volume = float(np.prod(widths))
    if not np.isfinite(box_volume) or box_volume <= 0:
        raise ValueError("hypervolume bounding box must have positive finite volume")
    rng = np.random.default_rng(seed)
    dominated_count = 0
    completed = 0
    chunk_size = 4096
    while completed < samples:
        count = min(chunk_size, samples - completed)
        candidates = lower + rng.random((count, points.shape[1])) * widths
        dominated = np.zeros(count, dtype=bool)
        for point in points:
            dominated |= np.all(point <= candidates, axis=1)
            if dominated.all():
                break
        dominated_count += int(dominated.sum())
        completed += count
    fraction = dominated_count / samples
    standard_error = box_volume * float(np.sqrt(fraction * (1.0 - fraction) / samples))
    return {
        "value": box_volume * fraction,
        "method": "monte_carlo",
        "samples": samples,
        "seed": int(seed),
        "standard_error": standard_error,
        "approximate_95_percent_interval": [
            max(0.0, box_volume * fraction - 1.96 * standard_error),
            min(box_volume, box_volume * fraction + 1.96 * standard_error),
        ],
    }


def generational_distance(
    approximation: Sequence[Sequence[float]] | np.ndarray,
    reference_front: Sequence[Sequence[float]] | np.ndarray,
) -> float:
    """Mean Euclidean distance from approximation points to nearest reference point."""
    a, r = _front(approximation, "approximation"), _front(reference_front, "reference_front")
    if a.shape[1] != r.shape[1]:
        raise ValueError("fronts must have the same number of objectives")
    distances = np.linalg.norm(a[:, None, :] - r[None, :, :], axis=2)
    return float(np.mean(np.min(distances, axis=1)))


def inverted_generational_distance(
    approximation: Sequence[Sequence[float]] | np.ndarray,
    reference_front: Sequence[Sequence[float]] | np.ndarray,
) -> float:
    """Mean Euclidean distance from reference points to nearest approximation point."""
    a, r = _front(approximation, "approximation"), _front(reference_front, "reference_front")
    if a.shape[1] != r.shape[1]:
        raise ValueError("fronts must have the same number of objectives")
    distances = np.linalg.norm(r[:, None, :] - a[None, :, :], axis=2)
    return float(np.mean(np.min(distances, axis=1)))


def spacing(values: Sequence[Sequence[float]] | np.ndarray) -> float:
    """Sample standard deviation of nearest-neighbour Euclidean distances."""
    points = nondominated_front(values)
    if len(points) < 2:
        return 0.0
    distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
    np.fill_diagonal(distances, np.inf)
    nearest = np.min(distances, axis=1)
    return float(np.std(nearest, ddof=1)) if len(nearest) > 1 else 0.0


def additive_epsilon_indicator(
    approximation: Sequence[Sequence[float]] | np.ndarray,
    reference_front: Sequence[Sequence[float]] | np.ndarray,
) -> float:
    """Unary additive epsilon indicator; lower is better for minimization."""
    a, r = _front(approximation, "approximation"), _front(reference_front, "reference_front")
    if a.shape[1] != r.shape[1]:
        raise ValueError("fronts must have the same number of objectives")
    worst_best = np.max(a[None, :, :] - r[:, None, :], axis=2)
    return float(np.max(np.min(worst_best, axis=1)))


def coverage(approximation: Sequence[Sequence[float]] | np.ndarray,
             other_front: Sequence[Sequence[float]] | np.ndarray) -> float:
    """C(A,B): fraction of B weakly dominated by at least one point in A."""
    a, b = _front(approximation, "approximation"), _front(other_front, "other_front")
    if a.shape[1] != b.shape[1]:
        raise ValueError("fronts must have the same number of objectives")
    dominated = np.any(np.all(a[:, None, :] <= b[None, :, :], axis=2), axis=0)
    return float(np.mean(dominated))


def evaluate_pareto_quality(
    approximation: Sequence[Sequence[float]] | np.ndarray,
    *, reference_point: Sequence[float] | None = None,
    reference_front: Sequence[Sequence[float]] | np.ndarray | None = None,
    seed: int = 2026, samples: int = 100_000,
) -> dict[str, Any]:
    """Calculate available indicators without inventing a reference front/point."""
    points = nondominated_front(approximation)
    result: dict[str, Any] = {
        "objective_count": int(points.shape[1]),
        "input_points": int(len(_front(approximation, "approximation"))),
        "nondominated_points": int(len(points)),
        "spacing": spacing(points),
        "interpretation": (
            "Indicators are descriptive of the supplied approximation set. They do not prove "
            "global Pareto optimality; GD, IGD, epsilon and coverage require an explicit "
            "reference front."
        ),
    }
    if reference_point is not None:
        result["hypervolume"] = hypervolume(points, reference_point, seed=seed, samples=samples)
    if reference_front is not None:
        ref = _front(reference_front, "reference_front")
        if ref.shape[1] != points.shape[1]:
            raise ValueError("reference_front must have the same number of objectives")
        result.update({
            "generational_distance": generational_distance(points, ref),
            "inverted_generational_distance": inverted_generational_distance(points, ref),
            "additive_epsilon": additive_epsilon_indicator(points, ref),
            "coverage_of_reference": coverage(points, ref),
        })
    return result
