# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-CUSTOM-0100

from __future__ import annotations

import ast
import math
import re
from typing import Any, Mapping

from metaheuristic_lab.engineering.base import (
    ConstraintSpec, DesignVariable, EngineeringProblem,
)

_FUNCTIONS = {
    "abs": abs, "min": min, "max": max, "sqrt": math.sqrt,
    "exp": math.exp, "log": math.log, "log10": math.log10,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
}
_CONSTANTS = {"pi": math.pi, "e": math.e}
_ALLOWED_NODES = (
    ast.Expression, ast.Constant, ast.Name, ast.Load, ast.BinOp, ast.UnaryOp,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd,
    ast.Call,
)


def compile_expression(expression: str, variable_names: set[str]):
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 500:
        raise ValueError("expression must be a non-empty string of at most 500 characters")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"invalid expression: {exc.msg}") from exc
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise ValueError(f"unsupported expression syntax: {type(node).__name__}")
        if isinstance(node, ast.Name):
            if node.id not in variable_names | set(_FUNCTIONS) | set(_CONSTANTS):
                raise ValueError(f"unknown symbol in expression: {node.id}")
        if isinstance(node, ast.Constant):
            if not isinstance(node.value, (int, float)) or isinstance(node.value, bool):
                raise ValueError("only numeric constants are allowed")
            if not math.isfinite(float(node.value)) or abs(float(node.value)) > 1e12:
                raise ValueError("numeric constants must be finite and within ±1e12")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
                raise ValueError("only approved mathematical functions may be called")
            if node.keywords:
                raise ValueError("keyword arguments are not allowed in expressions")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if isinstance(node.right, ast.Constant) and abs(float(node.right.value)) > 12:
                raise ValueError("constant exponents must be within [-12, 12]")
    return compile(tree, "<morp-engineering-expression>", "eval")


class CustomEngineeringProblem(EngineeringProblem):
    def __init__(self, definition: Mapping[str, Any]) -> None:
        self.definition = dict(definition)
        self.id = str(definition["id"])
        self.name = str(definition["name"])
        self.category = str(definition.get("category", "custom"))
        self.summary = str(definition.get("summary", "User-defined engineering design problem."))
        self.description = str(definition.get("description", "Custom expression-based engineering model."))
        self.reference = str(definition.get("reference", "User-supplied formulation; validate independently."))
        raw_variables = definition.get("variables", [])
        if not isinstance(raw_variables, list) or not 1 <= len(raw_variables) <= 30:
            raise ValueError("custom problem requires 1 to 30 variables")
        self.variables = tuple(
            DesignVariable(
                name=str(item["name"]), lower=float(item["lower"]), upper=float(item["upper"]),
                kind=str(item.get("kind", "real")), step=(
                    float(item["step"]) if item.get("step") is not None else None
                ),
                unit=str(item.get("unit", "")), description=str(item.get("description", "")),
            )
            for item in raw_variables
        )
        names = {item.name for item in self.variables}
        if len(names) != len(self.variables):
            raise ValueError("custom variable names must be unique")
        reserved = names & (set(_FUNCTIONS) | set(_CONSTANTS))
        if reserved:
            raise ValueError(f"custom variable names cannot shadow math symbols: {sorted(reserved)}")
        raw_constraints = definition.get("constraints", [])
        if not isinstance(raw_constraints, list) or len(raw_constraints) > 50:
            raise ValueError("custom problem supports at most 50 constraints")
        self.constraints = tuple(
            ConstraintSpec(
                name=str(item["name"]), sense=str(item.get("sense", "le")),
                scale=float(item.get("scale", 1.0)),
                description=str(item.get("description", "")),
                tolerance=float(item.get("tolerance", 1e-8)),
            )
            for item in raw_constraints
        )
        if len({item.name for item in self.constraints}) != len(self.constraints):
            raise ValueError("custom constraint names must be unique")

        raw_objectives = definition.get("objectives")
        if raw_objectives is None:
            raw_objectives = [{"name": "objective", "expression": definition.get("objective", "")}]
        if not isinstance(raw_objectives, list) or not 1 <= len(raw_objectives) <= 5:
            raise ValueError("custom problem requires 1 to 5 objectives")
        self._objectives = [
            (str(item["name"]), compile_expression(str(item["expression"]), names))
            for item in raw_objectives
        ]
        if len({name for name, _ in self._objectives}) != len(self._objectives):
            raise ValueError("objective names must be unique")
        self._constraints = [
            (spec.name, compile_expression(str(raw["expression"]), names))
            for spec, raw in zip(self.constraints, raw_constraints)
        ]
        self.objective_name = self._objectives[0][0]
        self.objective_labels = tuple(name for name, _ in self._objectives)

    def _namespace(self, x: Mapping[str, float]) -> dict[str, Any]:
        return {**_FUNCTIONS, **_CONSTANTS, **dict(x)}

    def objective(self, x: Mapping[str, float]) -> float:
        try:
            return float(eval(self._objectives[0][1], {"__builtins__": {}}, self._namespace(x)))
        except Exception as exc:
            raise ValueError(f"custom objective evaluation failed: {type(exc).__name__}: {exc}") from exc

    def objective_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        try:
            return {
                name: float(eval(code, {"__builtins__": {}}, self._namespace(x)))
                for name, code in self._objectives
            }
        except Exception as exc:
            raise ValueError(f"custom objective evaluation failed: {type(exc).__name__}: {exc}") from exc

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        try:
            return {
                name: float(eval(code, {"__builtins__": {}}, self._namespace(x)))
                for name, code in self._constraints
            }
        except Exception as exc:
            raise ValueError(f"custom constraint evaluation failed: {type(exc).__name__}: {exc}") from exc

    def metadata(self) -> dict[str, Any]:
        data = super().metadata()
        data["custom"] = True
        data["expressions"] = {
            "objectives": [
                {"name": name, "expression": str(raw["expression"])}
                for (name, _), raw in zip(self._objectives, self.definition.get(
                    "objectives", [{"name": "objective", "expression": self.definition.get("objective", "")}]
                ))
            ],
            "constraints": [
                {"name": spec.name, "expression": str(raw["expression"])}
                for spec, raw in zip(self.constraints, self.definition.get("constraints", []))
            ],
        }
        return data


def normalize_custom_definition(payload: Mapping[str, Any]) -> dict[str, Any]:
    definition = dict(payload)
    name = str(definition.get("name", "")).strip()
    if not name or len(name) > 80:
        raise ValueError("problem name must contain 1 to 80 characters")
    slug = re.sub(r"[^a-z0-9]+", "_", name.casefold()).strip("_")
    if not slug:
        raise ValueError("problem name must contain letters or digits")
    definition["id"] = f"custom_{slug}"
    definition["name"] = name
    # Construct once here so all fields and expressions are validated before persistence.
    CustomEngineeringProblem(definition)
    return definition
