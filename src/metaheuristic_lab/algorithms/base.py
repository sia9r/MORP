# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-A2792B6510B15DE6

from abc import ABC, abstractmethod
from typing import Any, Callable

from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.core.result import OptimizationResult

ProgressCallback = Callable[[dict[str, Any]], None]


class OptimizationAlgorithm(ABC):
    """Common contract for continuous single-objective minimizers."""

    name = "abstract"
    family = "other"
    description = "Optimization algorithm"

    @abstractmethod
    def optimize(
        self,
        problem: ContinuousProblem,
        *,
        seed: int,
        max_evals: int,
        progress_callback: ProgressCallback | None = None,
    ) -> OptimizationResult:
        raise NotImplementedError
