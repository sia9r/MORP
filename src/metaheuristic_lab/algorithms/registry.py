# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-0D4EC2618CD3C72B

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.algorithms.particle_swarm import ParticleSwarmOptimization
from metaheuristic_lab.algorithms.random_search import RandomSearch


@dataclass(frozen=True)
class AlgorithmInfo:
    name: str
    family: str
    description: str
    role: str


class AlgorithmRegistry:
    """Factory registry; algorithms are created per run to avoid shared state."""

    def __init__(self) -> None:
        self._factories: dict[str, tuple[Callable[..., OptimizationAlgorithm], AlgorithmInfo]] = {}

    def register(
        self,
        name: str,
        factory: Callable[..., OptimizationAlgorithm],
        *,
        family: str,
        description: str,
        role: str = "baseline",
    ) -> None:
        if not name or name in self._factories:
            raise ValueError(f"algorithm name is empty or already registered: {name!r}")
        self._factories[name] = (
            factory,
            AlgorithmInfo(name, family, description, role),
        )

    def create(self, name: str, **kwargs) -> OptimizationAlgorithm:
        try:
            factory, _ = self._factories[name]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc
        return factory(**kwargs)

    def list(self) -> list[AlgorithmInfo]:
        return [info for _, info in self._factories.values()]

    def names(self) -> list[str]:
        return list(self._factories)


def get_algorithm_registry() -> AlgorithmRegistry:
    registry = AlgorithmRegistry()
    registry.register(
        "RandomSearch", RandomSearch, family="baseline",
        description=RandomSearch.description, role="smoke-test/baseline",
    )
    registry.register(
        "PSO", ParticleSwarmOptimization, family="swarm",
        description=ParticleSwarmOptimization.description,
    )
    registry.register(
        "DE", DifferentialEvolution, family="evolutionary",
        description=DifferentialEvolution.description,
    )
    return registry
