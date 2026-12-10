# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-BASE-0100

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Mapping, Sequence
import math

from metaheuristic_lab.metadata import engineering_tags


@dataclass(frozen=True)
class DesignVariable:
    """A bounded engineering design variable.

    ``kind`` may be real, integer, binary or discrete. Discrete variables use
    ``step`` as the grid spacing, anchored at ``lower``.
    """
    name: str
    lower: float
    upper: float
    kind: str = "real"
    step: float | None = None
    unit: str = ""
    description: str = ""

    def __post_init__(self) -> None:
        if not self.name or not self.name.isidentifier():
            raise ValueError(f"invalid design variable name: {self.name!r}")
        if not (math.isfinite(self.lower) and math.isfinite(self.upper) and self.lower < self.upper):
            raise ValueError(f"invalid bounds for variable {self.name}")
        if self.kind not in {"real", "integer", "binary", "discrete"}:
            raise ValueError(f"unsupported variable kind: {self.kind}")
        if self.kind == "binary" and (self.lower, self.upper) != (0, 1):
            raise ValueError("binary variables must have bounds [0, 1]")
        if self.kind == "discrete" and (self.step is None or self.step <= 0):
            raise ValueError("discrete variables require a positive step")

    def repair(self, value: float) -> float:
        value = min(self.upper, max(self.lower, float(value)))
        if self.kind == "binary":
            return float(int(value >= 0.5))
        if self.kind == "integer":
            return float(min(self.upper, max(self.lower, round(value))))
        if self.kind == "discrete":
            assert self.step is not None
            steps = round((value - self.lower) / self.step)
            return float(min(self.upper, max(self.lower, self.lower + steps * self.step)))
        return value

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name, "lower": self.lower, "upper": self.upper,
            "kind": self.kind, "step": self.step, "unit": self.unit,
            "description": self.description,
        }


@dataclass(frozen=True)
class ConstraintSpec:
    """Constraint convention: g(x) <= 0, g(x) >= 0, or h(x) == 0."""
    name: str
    sense: str = "le"
    scale: float = 1.0
    description: str = ""
    tolerance: float = 1e-8

    def __post_init__(self) -> None:
        if self.sense not in {"le", "ge", "eq"}:
            raise ValueError(f"unsupported constraint sense: {self.sense}")
        if not math.isfinite(self.scale) or self.scale <= 0:
            raise ValueError("constraint scale must be finite and positive")
        if self.tolerance < 0:
            raise ValueError("constraint tolerance must be non-negative")

    def violation(self, value: float) -> float:
        if self.sense == "le":
            raw = max(0.0, value - self.tolerance)
        elif self.sense == "ge":
            raw = max(0.0, -value - self.tolerance)
        else:
            raw = max(0.0, abs(value) - self.tolerance)
        return raw / self.scale


@dataclass
class EngineeringEvaluation:
    objective: float
    decision_variables: dict[str, float]
    constraint_values: dict[str, float]
    total_violation: float
    feasible: bool
    objectives: dict[str, float]
    normalized_violations: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "objective": self.objective,
            "objectives": dict(self.objectives),
            "decision_variables": dict(self.decision_variables),
            "constraint_values": dict(self.constraint_values),
            "normalized_violations": dict(self.normalized_violations),
            "total_violation": self.total_violation,
            "feasible": self.feasible,
        }


class EngineeringProblem(ABC):
    """Base contract for bounded, constrained engineering design problems."""
    id: str
    name: str
    category: str = "mechanical"
    summary: str = ""
    description: str = ""
    reference: str = ""
    variables: tuple[DesignVariable, ...] = ()
    constraints: tuple[ConstraintSpec, ...] = ()
    objective_name: str = "objective"
    objective_labels: tuple[str, ...] | None = None
    reference_best_objective: float | None = None
    reference_best_design: Mapping[str, float] | None = None
    reference_best_note: str = ""
    reference_feasible_design: Mapping[str, float] | None = None
    reference_feasible_note: str = ""

    @abstractmethod
    def objective(self, x: Mapping[str, float]) -> float:
        """Return the primary minimization objective."""

    @abstractmethod
    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        """Return raw constraint functions in the senses declared by ``constraints``."""

    def objective_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        return {self.objective_name: self.objective(x)}

    def repair_variables(self, values: Mapping[str, float]) -> dict[str, float]:
        expected = {item.name for item in self.variables}
        missing = expected - set(values)
        unknown = set(values) - expected
        if missing or unknown:
            raise ValueError(f"design variables mismatch; missing={sorted(missing)}, unknown={sorted(unknown)}")
        repaired = {}
        for variable in self.variables:
            value = float(values[variable.name])
            if not math.isfinite(value):
                raise ValueError(f"{variable.name} must be finite")
            repaired[variable.name] = variable.repair(value)
        return repaired

    def repair_vector(self, vector: Sequence[float]) -> list[float]:
        if len(vector) != len(self.variables):
            raise ValueError(f"expected {len(self.variables)} design variables")
        mapping = {variable.name: float(value) for variable, value in zip(self.variables, vector)}
        repaired = self.repair_variables(mapping)
        return [repaired[item.name] for item in self.variables]

    def evaluate(self, decision_variables: Mapping[str, float]) -> EngineeringEvaluation:
        x = self.repair_variables(decision_variables)
        objective = float(self.objective(x))
        if not math.isfinite(objective):
            raise ValueError("engineering objective returned a non-finite value")
        raw = dict(self.constraint_values(x))
        expected = {item.name for item in self.constraints}
        if set(raw) != expected:
            raise ValueError(
                f"constraint output mismatch; expected={sorted(expected)}, received={sorted(raw)}"
            )
        raw = {name: float(value) for name, value in raw.items()}
        if not all(math.isfinite(value) for value in raw.values()):
            raise ValueError("engineering constraints returned non-finite values")
        specs = {item.name: item for item in self.constraints}
        violations = {name: specs[name].violation(value) for name, value in raw.items()}
        objectives = {str(k): float(v) for k, v in self.objective_values(x).items()}
        if not objectives or not all(math.isfinite(v) for v in objectives.values()):
            raise ValueError("engineering objectives must be finite and non-empty")
        total = float(sum(violations.values()))
        return EngineeringEvaluation(
            objective=objective,
            decision_variables=x,
            constraint_values=raw,
            total_violation=total,
            feasible=total <= 1e-12,
            objectives=objectives,
            normalized_violations=violations,
        )

    def evaluate_vector(self, vector: Sequence[float]) -> EngineeringEvaluation:
        repaired = self.repair_vector(vector)
        return self.evaluate({v.name: x for v, x in zip(self.variables, repaired)})

    def metadata(self, *, source: str = "builtin") -> dict[str, Any]:
        return {
            "id": self.id, "name": self.name, "category": self.category,
            "summary": self.summary, "description": self.description,
            "reference": self.reference, "objective_name": self.objective_name,
            "variables": [item.to_dict() for item in self.variables],
            "constraints": [
                {"name": c.name, "sense": c.sense, "scale": c.scale,
                 "description": c.description, "tolerance": c.tolerance}
                for c in self.constraints
            ],
            "objectives": list(self.objective_labels or (self.objective_name,)),
            "variable_count": len(self.variables),
            "constraint_count": len(self.constraints),
            "problem_type": "multiobjective" if len(self.objective_labels or (self.objective_name,)) > 1 else "single_objective",
            "tags": engineering_tags(self, source=source),
            "capabilities": {
                "objective_modes": [
                    "multi-objective" if len(self.objective_labels or (self.objective_name,)) > 1
                    else "single-objective"
                ],
                "variable_types": sorted({item.kind for item in self.variables}),
                "constrained": bool(self.constraints),
                "constraint_count": len(self.constraints),
                "supports_nsga2": len(self.objective_labels or (self.objective_name,)) > 1,
            },
            "is_executable": True,
            "reference_best": (
                None
                if self.reference_best_objective is None
                else {
                    "objective": float(self.reference_best_objective),
                    "design": dict(self.reference_best_design or {}),
                    "note": self.reference_best_note,
                }
            ),
            "reference_feasible_design": (
                None if self.reference_feasible_design is None
                else {
                    "design": dict(self.reference_feasible_design),
                    "note": self.reference_feasible_note,
                }
            ),
        }
