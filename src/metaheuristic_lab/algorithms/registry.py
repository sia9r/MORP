# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-0A7A35BBF06C9E6C

from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import Any, Callable

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
from metaheuristic_lab.algorithms.artificial_bee_colony import ArtificialBeeColony
from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.algorithms.genetic_algorithm import RealCodedGeneticAlgorithm
from metaheuristic_lab.algorithms.grey_wolf import GreyWolfOptimizer
from metaheuristic_lab.algorithms.particle_swarm import ParticleSwarmOptimization
from metaheuristic_lab.algorithms.random_search import RandomSearch
from metaheuristic_lab.algorithms.simulated_annealing import SimulatedAnnealing
from metaheuristic_lab.algorithms.whale_optimization import WhaleOptimizationAlgorithm


@dataclass(frozen=True)
class AlgorithmInfo:
    name: str
    family: str
    description: str
    role: str
    display_name: str
    equation: str = "See plugin documentation."
    update_rule: str = "Provided by the registered implementation."
    pseudocode: tuple[str, ...] = ()
    complexity: str = "Not declared by plugin."
    scientific_note: str = "Third-party plugin; inspect its source and citation before research use."
    parameters: tuple[dict[str, Any], ...] = ()
    source: str = "builtin"


class AlgorithmRegistry:
    """Factory registry; algorithms are created per run to avoid shared state."""

    def __init__(self) -> None:
        self._factories: dict[str, tuple[Callable[..., OptimizationAlgorithm], AlgorithmInfo]] = {}
        self.plugin_diagnostics: list[dict[str, str]] = []

    def register(
        self,
        name: str,
        factory: Callable[..., OptimizationAlgorithm],
        *,
        family: str,
        description: str,
        role: str = "baseline",
        display_name: str | None = None,
        equation: str = "See plugin documentation.",
        update_rule: str = "Provided by the registered implementation.",
        pseudocode: tuple[str, ...] | list[str] = (),
        complexity: str = "Not declared by plugin.",
        scientific_note: str = "Third-party plugin; inspect its source and citation before research use.",
        parameters: tuple[dict[str, Any], ...] | list[dict[str, Any]] = (),
        source: str = "builtin",
    ) -> None:
        if not name or name in self._factories:
            raise ValueError(f"algorithm name is empty or already registered: {name!r}")
        if not callable(factory):
            raise TypeError("algorithm factory must be callable")
        info = AlgorithmInfo(
            name=name,
            family=family,
            description=description,
            role=role,
            display_name=display_name or name,
            equation=equation,
            update_rule=update_rule,
            pseudocode=tuple(pseudocode),
            complexity=complexity,
            scientific_note=scientific_note,
            parameters=tuple(dict(item) for item in parameters),
            source=source,
        )
        self._factories[name] = (factory, info)

    def create(self, name: str, **kwargs: Any) -> OptimizationAlgorithm:
        try:
            factory, _ = self._factories[name]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc
        instance = factory(**kwargs)
        if not isinstance(instance, OptimizationAlgorithm):
            raise TypeError(
                f"algorithm factory {name!r} returned {type(instance).__name__}; "
                "expected an OptimizationAlgorithm"
            )
        return instance

    def factory(self, name: str) -> Callable[..., OptimizationAlgorithm]:
        try:
            return self._factories[name][0]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc

    def info(self, name: str) -> AlgorithmInfo:
        try:
            return self._factories[name][1]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc

    def list(self) -> list[AlgorithmInfo]:
        return [info for _, info in self._factories.values()]

    def names(self) -> list[str]:
        return list(self._factories)

    def records(self) -> list[dict[str, Any]]:
        return [
            {
                "id": info.name,
                "name": info.name,
                "display_name": info.display_name,
                "base_algorithm": info.name,
                "family": info.family,
                "role": info.role,
                "description": info.description,
                "equation": info.equation,
                "update_rule": info.update_rule,
                "pseudocode": list(info.pseudocode),
                "complexity": info.complexity,
                "scientific_note": info.scientific_note,
                "parameters": [dict(item) for item in info.parameters],
                "is_custom": False,
                "source": info.source,
            }
            for info in self.list()
        ]

    def _load_entry_point_plugins(self) -> None:
        try:
            candidates = entry_points(group="morp.algorithms")
        except TypeError:  # Python 3.10 compatibility
            candidates = entry_points().get("morp.algorithms", [])

        for point in sorted(candidates, key=lambda item: item.name.casefold()):
            try:
                factory = point.load()
                if not callable(factory):
                    raise TypeError("entry point must resolve to a callable factory/class")
                metadata = getattr(factory, "morp_metadata", {})
                if not isinstance(metadata, dict):
                    metadata = {}
                self.register(
                    point.name,
                    factory,
                    family=str(metadata.get("family", getattr(factory, "family", "plugin"))),
                    description=str(metadata.get(
                        "description", getattr(factory, "description", "Third-party MORP algorithm plugin.")
                    )),
                    role=str(metadata.get("role", "third-party plugin")),
                    display_name=str(metadata.get("display_name", getattr(factory, "name", point.name))),
                    equation=str(metadata.get("equation", "See plugin documentation.")),
                    update_rule=str(metadata.get("update_rule", "Provided by the registered implementation.")),
                    pseudocode=metadata.get("pseudocode", ()),
                    complexity=str(metadata.get("complexity", "Not declared by plugin.")),
                    scientific_note=str(metadata.get(
                        "scientific_note",
                        "Third-party plugin; inspect its source, validation and citation before research use.",
                    )),
                    parameters=(),
                    source=f"entry-point:{point.group}",
                )
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "loaded",
                    "message": "Algorithm entry point registered.",
                })
            except Exception as exc:
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "error",
                    "message": f"{type(exc).__name__}: {exc}",
                })


def get_algorithm_registry(*, discover_plugins: bool = True) -> AlgorithmRegistry:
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
    registry.register(
        "GWO", GreyWolfOptimizer, family="swarm",
        description=GreyWolfOptimizer.description,
    )
    registry.register(
        "WOA", WhaleOptimizationAlgorithm, family="swarm",
        description=WhaleOptimizationAlgorithm.description,
    )
    registry.register(
        "ABC", ArtificialBeeColony, family="swarm",
        description=ArtificialBeeColony.description,
    )
    registry.register(
        "GA", RealCodedGeneticAlgorithm, family="evolutionary",
        description=RealCodedGeneticAlgorithm.description,
    )
    registry.register(
        "SA", SimulatedAnnealing, family="trajectory",
        description=SimulatedAnnealing.description,
    )
    if discover_plugins:
        registry._load_entry_point_plugins()
    return registry
