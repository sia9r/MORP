# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-8AB42DDA9E407904

from __future__ import annotations

import json
import re
import tempfile
import uuid
from pathlib import Path
from typing import Any

from metaheuristic_lab.algorithms.catalog import (
    ALGORITHM_CATALOG,
    algorithm_record,
    normalize_parameters,
)


class AlgorithmProfileStore:
    """Persistent, safe parameter profiles; no user-supplied Python is executed."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()
        self.path = self.project_root / "configs" / "user_algorithm_profiles.json"

    def list(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        return [self._record(item) for item in raw if self._is_valid_stored(item)]

    def get(self, profile_id: str) -> dict[str, Any] | None:
        return next((item for item in self.list() if item["id"] == profile_id), None)

    def create(self, name: str, base_algorithm: str, parameters: dict[str, Any]) -> dict[str, Any]:
        self._validate_name(name)
        if base_algorithm not in ALGORITHM_CATALOG:
            raise ValueError(f"Algorithm {base_algorithm!r} does not expose a safe built-in parameter schema")
        normalized = normalize_parameters(base_algorithm, parameters)
        profiles = self._raw()
        if any(item.get("name", "").casefold() == name.casefold() for item in profiles):
            raise ValueError("A profile with this name already exists")
        item = {
            "id": f"profile-{uuid.uuid4().hex[:12]}",
            "name": name.strip(),
            "base_algorithm": base_algorithm,
            "parameters": normalized,
        }
        profiles.append(item)
        self._save(profiles)
        return self._record(item)

    def update(
        self, profile_id: str, name: str, parameters: dict[str, Any]
    ) -> dict[str, Any] | None:
        self._validate_name(name)
        profiles = self._raw()
        target = next((item for item in profiles if item.get("id") == profile_id), None)
        if target is None:
            return None
        if any(
            item.get("id") != profile_id and item.get("name", "").casefold() == name.casefold()
            for item in profiles
        ):
            raise ValueError("A profile with this name already exists")
        normalized = normalize_parameters(target["base_algorithm"], parameters)
        target.update({"name": name.strip(), "parameters": normalized})
        self._save(profiles)
        return self._record(target)

    def delete(self, profile_id: str) -> bool:
        profiles = self._raw()
        updated = [item for item in profiles if item.get("id") != profile_id]
        if len(updated) == len(profiles):
            return False
        self._save(updated)
        return True

    def configurations(self, profile_ids: list[str]) -> dict[str, dict[str, Any]]:
        selected = set(profile_ids)
        result: dict[str, dict[str, Any]] = {}
        for profile in self._raw():
            if profile["id"] in selected:
                result[profile["id"]] = {
                    "name": profile["name"],
                    "base_algorithm": profile["base_algorithm"],
                    "parameters": normalize_parameters(
                        profile["base_algorithm"], profile["parameters"]
                    ),
                }
        return result

    def _raw(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        return [item for item in raw if self._is_valid_stored(item)]

    @staticmethod
    def _is_valid_stored(item: Any) -> bool:
        if not (
            isinstance(item, dict)
            and isinstance(item.get("id"), str)
            and re.fullmatch(r"profile-[a-f0-9]{12}", item["id"]) is not None
            and isinstance(item.get("name"), str)
            and item.get("base_algorithm") in ALGORITHM_CATALOG
            and isinstance(item.get("parameters"), dict)
        ):
            return False
        try:
            normalize_parameters(item["base_algorithm"], item["parameters"])
        except (TypeError, ValueError):
            return False
        return True

    def _record(self, profile: dict[str, Any]) -> dict[str, Any]:
        base = algorithm_record(profile["base_algorithm"])
        parameter_specs = {
            item["key"]: item for item in ALGORITHM_CATALOG[profile["base_algorithm"]]["parameters"]
        }
        effective_parameters = normalize_parameters(
            profile["base_algorithm"], profile["parameters"]
        )
        return {
            **base,
            "id": profile["id"],
            "name": profile["name"],
            "display_name": profile["name"],
            "parameters": [
                dict(spec, value=effective_parameters[key])
                for key, spec in parameter_specs.items()
            ],
            "parameter_schema": [dict(spec) for spec in base["parameter_schema"]],
            "tags": sorted(set(base.get("tags", [])) | {"source:custom-profile"}),
            "capabilities": dict(base.get("capabilities", {})),
            "is_custom": True,
            "source": "custom-profile",
        }

    @staticmethod
    def _validate_name(name: str) -> None:
        if not isinstance(name, str) or not 2 <= len(name.strip()) <= 48:
            raise ValueError("Profile name must contain 2–48 characters")
        if not re.fullmatch(r"[\w .()-]+", name.strip(), flags=re.UNICODE):
            raise ValueError("Profile name contains unsupported characters")

    def _save(self, profiles: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(profiles, indent=2, ensure_ascii=False)
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=self.path.parent, delete=False, suffix=".tmp"
        ) as handle:
            handle.write(payload)
            temporary = Path(handle.name)
        temporary.replace(self.path)
