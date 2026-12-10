# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-STORE-0100

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from metaheuristic_lab.engineering.custom import CustomEngineeringProblem, normalize_custom_definition


def load_custom_definitions(path: str | Path) -> list[dict[str, Any]]:
    source = Path(path)
    if not source.exists():
        return []
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read custom engineering problems: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError("custom engineering problem store must contain a JSON list")
    return [normalize_custom_definition(item) for item in data]


def load_custom_problems(path: str | Path) -> list[CustomEngineeringProblem]:
    return [CustomEngineeringProblem(item) for item in load_custom_definitions(path)]


def save_custom_definition(path: str | Path, payload: dict[str, Any]) -> CustomEngineeringProblem:
    source = Path(path)
    definition = normalize_custom_definition(payload)
    existing = load_custom_definitions(source)
    if any(item["id"] == definition["id"] for item in existing):
        raise ValueError(f"a custom problem named {definition['name']!r} already exists")
    existing.append(definition)
    source.parent.mkdir(parents=True, exist_ok=True)
    temporary = source.with_suffix(source.suffix + ".tmp")
    temporary.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(source)
    return CustomEngineeringProblem(definition)
