# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-A53D62D0831C7C71

from __future__ import annotations

from metaheuristic_lab.benchmarks.classical import classical_benchmarks
from metaheuristic_lab.core.problem import ContinuousProblem


def get_benchmark_registry(dimension: int = 30) -> dict[str, ContinuousProblem]:
    """Return the validated-in-code classical benchmark catalog.

    CEC providers are intentionally not registered here until their numerical
    definitions, shift/rotation data, biases, and reference values are verified.
    """
    return classical_benchmarks(dimension)
