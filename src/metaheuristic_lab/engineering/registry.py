# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-REGISTRY-0100

from __future__ import annotations

from importlib.metadata import entry_points
from typing import Callable

from metaheuristic_lab.engineering.base import EngineeringProblem
from metaheuristic_lab.engineering.catalog import BUILTIN_ENGINEERING_PROBLEMS
from metaheuristic_lab.plugins.manager import is_plugin_enabled


class EngineeringRegistry:
    def __init__(self) -> None:
        self._factories: dict[str, Callable[[], EngineeringProblem]] = {}
        self._sources: dict[str, str] = {}
        self.plugin_diagnostics: list[dict[str, str]] = []
        for problem_type in BUILTIN_ENGINEERING_PROBLEMS:
            self.register(problem_type)

    def register(self, factory: Callable[[], EngineeringProblem], *, source: str = "builtin") -> None:
        if not callable(factory):
            raise TypeError("engineering problem plugin must be a callable factory")
        instance = factory()
        if not isinstance(instance, EngineeringProblem):
            raise TypeError("engineering factory must return an EngineeringProblem")
        if not instance.id or instance.id in self._factories:
            raise ValueError(f"engineering problem id is empty or duplicated: {instance.id!r}")
        self._factories[instance.id] = factory
        self._sources[instance.id] = source

    def get(self, problem_id: str) -> EngineeringProblem:
        try:
            return self._factories[problem_id]()
        except KeyError as exc:
            raise KeyError(f"unknown engineering problem: {problem_id}") from exc

    def list(self) -> list[EngineeringProblem]:
        return [factory() for factory in self._factories.values()]

    def source_for(self, problem_id: str) -> str:
        try:
            return self._sources[problem_id]
        except KeyError as exc:
            raise KeyError(f"unknown engineering problem: {problem_id}") from exc

    def load_plugins(self) -> None:
        try:
            candidates = entry_points(group="morp.engineering")
        except TypeError:
            candidates = entry_points().get("morp.engineering", [])
        for point in sorted(candidates, key=lambda item: item.name.casefold()):
            if not is_plugin_enabled("engineering", point.name):
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "status": "disabled",
                    "message": "Plugin is disabled by the local MORP plugin policy.",
                })
                continue
            try:
                self.register(point.load(), source=f"entry-point:{point.name}")
                self.plugin_diagnostics.append({
                    "plugin": point.name, "status": "loaded",
                    "message": "Engineering problem registered.",
                })
            except Exception as exc:
                self.plugin_diagnostics.append({
                    "plugin": point.name, "status": "error",
                    "message": f"{type(exc).__name__}: {exc}",
                })


def get_engineering_registry(*, discover_plugins: bool = True) -> EngineeringRegistry:
    registry = EngineeringRegistry()
    if discover_plugins:
        registry.load_plugins()
    return registry
