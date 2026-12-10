# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-0A7A35BBF06C9E6C

from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import Any, Callable, Mapping

from metaheuristic_lab.algorithms.catalog import ALGORITHM_CATALOG
from metaheuristic_lab.plugins.manager import is_plugin_enabled
from metaheuristic_lab.metadata import (
    algorithm_capabilities,
    algorithm_tags,
    validate_parameter_schema,
)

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
    tags: tuple[str, ...] = ()
    capabilities: dict[str, Any] | None = None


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
        tags: tuple[str, ...] | list[str] = (),
        capabilities: Mapping[str, Any] | None = None,
    ) -> None:
        if not name or name in self._factories:
            raise ValueError(f"algorithm name is empty or already registered: {name!r}")
        if not callable(factory):
            raise TypeError("algorithm factory must be callable")
        if isinstance(tags, str) or not isinstance(tags, (tuple, list)):
            raise TypeError("algorithm tags must be a list or tuple of namespaced strings")
        if any(not isinstance(tag, str) for tag in tags):
            raise TypeError("algorithm tags must contain only strings")
        parameter_schema = validate_parameter_schema(parameters, source=f"algorithm {name}")
        factory_capabilities = algorithm_capabilities(
            factory,
            explicit=capabilities,
            parameter_schema=parameter_schema,
        )
        is_population_based = bool(factory_capabilities["population_based"])
        normalized_tags = tuple(algorithm_tags(
            family=family,
            source=source,
            population_based=is_population_based,
            explicit=tags,
        ))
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
            parameters=parameter_schema,
            source=source,
            tags=normalized_tags,
            capabilities=factory_capabilities,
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
                "parameters": [
                    dict(item, value=item.get("default"))
                    for item in info.parameters
                ],
                "parameter_schema": [dict(item) for item in info.parameters],
                "tags": list(info.tags),
                "capabilities": dict(info.capabilities or {}),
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
            if not is_plugin_enabled("algorithms", point.name):
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "disabled",
                    "message": "Plugin is disabled by the local MORP plugin policy.",
                })
                continue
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
                    parameters=metadata.get("parameters", metadata.get("parameter_schema", ())),
                    source=f"entry-point:{point.group}",
                    tags=metadata.get("tags", ()),
                    capabilities=metadata.get("capabilities", {}),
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
        parameters=ALGORITHM_CATALOG["RandomSearch"]["parameters"],
    )
    registry.register(
        "PSO", ParticleSwarmOptimization, family="swarm",
        description=ParticleSwarmOptimization.description,
        parameters=ALGORITHM_CATALOG["PSO"]["parameters"],
    )
    registry.register(
        "DE", DifferentialEvolution, family="evolutionary",
        description=DifferentialEvolution.description,
        parameters=ALGORITHM_CATALOG["DE"]["parameters"],
    )
    registry.register(
        "GWO", GreyWolfOptimizer, family="swarm",
        description=GreyWolfOptimizer.description,
        parameters=ALGORITHM_CATALOG["GWO"]["parameters"],
    )
    registry.register(
        "WOA", WhaleOptimizationAlgorithm, family="swarm",
        description=WhaleOptimizationAlgorithm.description,
        parameters=ALGORITHM_CATALOG["WOA"]["parameters"],
    )
    registry.register(
        "ABC", ArtificialBeeColony, family="swarm",
        description=ArtificialBeeColony.description,
        parameters=ALGORITHM_CATALOG["ABC"]["parameters"],
    )
    registry.register(
        "GA", RealCodedGeneticAlgorithm, family="evolutionary",
        description=RealCodedGeneticAlgorithm.description,
        parameters=ALGORITHM_CATALOG["GA"]["parameters"],
    )
    registry.register(
        "SA", SimulatedAnnealing, family="trajectory",
        description=SimulatedAnnealing.description,
        parameters=ALGORITHM_CATALOG["SA"]["parameters"],
    )
    if discover_plugins:
        registry._load_entry_point_plugins()
    return registry
