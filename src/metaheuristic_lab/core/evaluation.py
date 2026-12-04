# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-43C151CF9FDCF740

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from metaheuristic_lab.core.problem import ContinuousProblem


class EvaluationBudgetExceeded(RuntimeError):
    """Raised when an algorithm attempts to exceed its objective budget."""


@dataclass
class ObjectiveEvaluator:
    """Centralized objective evaluation and exact NFE accounting."""

    problem: ContinuousProblem
    max_evals: int
    nfe: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.max_evals, int) or self.max_evals < 1:
            raise ValueError("max_evals must be a positive integer")

    @property
    def remaining(self) -> int:
        return self.max_evals - self.nfe

    def evaluate(self, x: Sequence[float] | np.ndarray) -> float:
        if self.nfe >= self.max_evals:
            raise EvaluationBudgetExceeded(
                f"Evaluation budget exhausted ({self.max_evals} objective calls)"
            )
        # Count the objective call even if the objective itself raises.
        self.nfe += 1
        return self.problem.evaluate(x)
