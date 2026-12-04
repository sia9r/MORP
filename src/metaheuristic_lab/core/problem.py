# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-7D91F07EADCFD5B8

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

import numpy as np


@dataclass(frozen=True)
class ContinuousProblem:
    """A bounded continuous minimization problem.

    Bounds may be scalars (broadcast to every coordinate) or per-coordinate
    sequences with exactly ``dimension`` entries.
    """

    name: str
    dimension: int
    lower_bound: float | Sequence[float]
    upper_bound: float | Sequence[float]
    objective: Callable[[np.ndarray], float]
    optimum: float = 0.0
    family: str = "classical"
    metadata: Mapping[str, Any] = field(default_factory=dict)
    _lower: np.ndarray = field(init=False, repr=False, compare=False)
    _upper: np.ndarray = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.name or not isinstance(self.name, str):
            raise ValueError("problem name must be a non-empty string")
        if not isinstance(self.dimension, int) or self.dimension < 1:
            raise ValueError("dimension must be a positive integer")
        if not callable(self.objective):
            raise TypeError("objective must be callable")

        try:
            lo = np.broadcast_to(np.asarray(self.lower_bound, dtype=float), (self.dimension,)).copy()
            hi = np.broadcast_to(np.asarray(self.upper_bound, dtype=float), (self.dimension,)).copy()
        except ValueError as exc:
            raise ValueError("bounds must be scalars or vectors matching dimension") from exc

        if not np.all(np.isfinite(lo)) or not np.all(np.isfinite(hi)):
            raise ValueError("bounds must be finite")
        if np.any(lo >= hi):
            raise ValueError("every lower bound must be smaller than its upper bound")
        if not np.isfinite(float(self.optimum)):
            raise ValueError("optimum must be finite")

        lo.setflags(write=False)
        hi.setflags(write=False)
        object.__setattr__(self, "_lower", lo)
        object.__setattr__(self, "_upper", hi)
        object.__setattr__(self, "metadata", dict(self.metadata))

    def bounds(self) -> tuple[np.ndarray, np.ndarray]:
        """Return writable copies of the lower and upper bound vectors."""
        return self._lower.copy(), self._upper.copy()

    def evaluate(self, x: Sequence[float] | np.ndarray) -> float:
        vector = np.asarray(x, dtype=float)
        if vector.shape != (self.dimension,) or not np.all(np.isfinite(vector)):
            raise ValueError(f"Expected a finite vector of shape ({self.dimension},)")
        value = np.asarray(self.objective(vector.copy()), dtype=float)
        if value.ndim != 0:
            raise ValueError("objective must return one scalar value")
        result = float(value)
        if not np.isfinite(result):
            raise ValueError("objective returned a non-finite value")
        return result
