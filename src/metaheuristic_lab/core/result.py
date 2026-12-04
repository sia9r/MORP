# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-FCD2FA8428C27CF4

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np


@dataclass
class OptimizationResult:
    best_position: np.ndarray
    best_fitness: float
    nfe: int
    runtime_seconds: float
    convergence: list[dict[str, float | int | None]]
    seed: int
    algorithm: str
    problem: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.best_position = np.asarray(self.best_position, dtype=float).copy()
        self.best_fitness = float(self.best_fitness)
        self.nfe = int(self.nfe)
        self.runtime_seconds = float(self.runtime_seconds)
        if self.nfe < 1:
            raise ValueError("result nfe must be >= 1")
        if not np.isfinite(self.best_fitness):
            raise ValueError("best_fitness must be finite")
        if not np.all(np.isfinite(self.best_position)):
            raise ValueError("best_position must be finite")

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "problem": self.problem,
            "seed": self.seed,
            "best_fitness": self.best_fitness,
            "best_position": self.best_position.tolist(),
            "nfe": self.nfe,
            "runtime_seconds": self.runtime_seconds,
            "convergence": list(self.convergence),
            "metadata": dict(self.metadata),
        }
