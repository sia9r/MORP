# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-EXPERIMENT-PRESETS-V019-0001

"""Versioned, JSON-only storage for reusable experiment workflows."""

from __future__ import annotations

import json
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from typing import Any
from uuid import uuid4


_PRESET_ID = re.compile(r"^[a-f0-9]{12}$")
_NAME_LIMIT = 80
_DESCRIPTION_LIMIT = 500
_TAG_LIMIT = 12
_MAX_PRESETS = 250
_MAX_CONFIG_BYTES = 128 * 1024
_SCHEMA_VERSION = "1.0"


class ExperimentPresetStore:
    """Persist validated experiment request snapshots without executing user code."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()
        self.path = self.project_root / "configs" / "experiment_presets.json"
        self._lock = RLock()

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            records = self._read_records()
            return sorted(records, key=lambda item: item["updated_at"], reverse=True)

    def get(self, preset_id: str) -> dict[str, Any] | None:
        self._validate_id(preset_id)
        with self._lock:
            return next(
                (self._public_record(item) for item in self._read_records()
                 if item["id"] == preset_id),
                None,
            )

    def create(
        self,
        *,
        name: str,
        description: str,
        tags: list[str],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        normalized = self._normalize_fields(name, description, tags, config)
        with self._lock:
            records = self._read_records()
            if len(records) >= _MAX_PRESETS:
                raise ValueError(f"The workflow library is limited to {_MAX_PRESETS} presets.")
            if any(item["name"].casefold() == normalized["name"].casefold() for item in records):
                raise ValueError("A workflow with this name already exists.")
            now = self._now()
            record = {
                "id": uuid4().hex[:12],
                **normalized,
                "schema_version": _SCHEMA_VERSION,
                "created_at": now,
                "updated_at": now,
            }
            records.append(record)
            self._write_records(records)
            return self._public_record(record)

    def update(
        self,
        preset_id: str,
        *,
        name: str,
        description: str,
        tags: list[str],
        config: dict[str, Any],
    ) -> dict[str, Any] | None:
        self._validate_id(preset_id)
        normalized = self._normalize_fields(name, description, tags, config)
        with self._lock:
            records = self._read_records()
            target = next((item for item in records if item["id"] == preset_id), None)
            if target is None:
                return None
            if any(
                item["id"] != preset_id
                and item["name"].casefold() == normalized["name"].casefold()
                for item in records
            ):
                raise ValueError("A workflow with this name already exists.")
            target.update(normalized)
            target["updated_at"] = self._now()
            self._write_records(records)
            return self._public_record(target)

    def delete(self, preset_id: str) -> bool:
        self._validate_id(preset_id)
        with self._lock:
            records = self._read_records()
            updated = [item for item in records if item["id"] != preset_id]
            if len(updated) == len(records):
                return False
            self._write_records(updated)
            return True

    @staticmethod
    def _normalize_fields(
        name: str, description: str, tags: list[str], config: dict[str, Any]
    ) -> dict[str, Any]:
        clean_name = str(name).strip()
        clean_description = str(description).strip()
        if not clean_name or len(clean_name) > _NAME_LIMIT:
            raise ValueError(f"Workflow name must contain 1 to {_NAME_LIMIT} characters.")
        if len(clean_description) > _DESCRIPTION_LIMIT:
            raise ValueError(f"Workflow description must be at most {_DESCRIPTION_LIMIT} characters.")
        if not isinstance(config, dict):
            raise ValueError("Workflow config must be a JSON object.")
        if not isinstance(tags, list):
            raise ValueError("Workflow tags must be a list of strings.")
        if len(tags) > _TAG_LIMIT:
            raise ValueError(f"At most {_TAG_LIMIT} tags may be attached to a workflow.")
        clean_tags: list[str] = []
        for raw in tags:
            tag = str(raw).strip()
            if not tag or len(tag) > 32:
                raise ValueError("Workflow tags must contain 1 to 32 characters.")
            if tag.casefold() not in {item.casefold() for item in clean_tags}:
                clean_tags.append(tag)
        try:
            # Round-trip through JSON rejects non-JSON values and detaches caller-owned objects.
            clean_config = json.loads(json.dumps(config, allow_nan=False))
        except (TypeError, ValueError) as exc:
            raise ValueError("Workflow config must contain finite JSON-compatible values only.") from exc
        if len(json.dumps(clean_config, ensure_ascii=False).encode("utf-8")) > _MAX_CONFIG_BYTES:
            raise ValueError(f"Workflow config exceeds the {_MAX_CONFIG_BYTES:,}-byte storage limit.")
        return {
            "name": clean_name,
            "description": clean_description,
            "tags": clean_tags,
            "config": clean_config,
        }

    @staticmethod
    def _validate_id(preset_id: str) -> None:
        if not _PRESET_ID.fullmatch(preset_id):
            raise ValueError("Invalid workflow ID.")

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _public_record(item: dict[str, Any]) -> dict[str, Any]:
        return json.loads(json.dumps(item))

    def _read_records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Workflow library cannot be read: {exc}") from exc
        if not isinstance(payload, dict) or payload.get("schema_version") != _SCHEMA_VERSION:
            raise ValueError("Workflow library schema is unsupported or malformed.")
        records = payload.get("presets")
        if not isinstance(records, list):
            raise ValueError("Workflow library has no valid presets list.")
        valid: list[dict[str, Any]] = []
        for item in records:
            if not isinstance(item, dict):
                continue
            try:
                self._validate_id(str(item.get("id", "")))
                normalized = self._normalize_fields(
                    item.get("name", ""), item.get("description", ""),
                    item.get("tags", []), item.get("config", {}),
                )
                if item.get("schema_version") != _SCHEMA_VERSION:
                    continue
                if not item.get("created_at") or not item.get("updated_at"):
                    continue
                valid.append({
                    "id": item["id"], **normalized,
                    "schema_version": _SCHEMA_VERSION,
                    "created_at": str(item["created_at"]),
                    "updated_at": str(item["updated_at"]),
                })
            except (TypeError, ValueError, KeyError):
                continue
        return valid

    def _write_records(self, records: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema_version": _SCHEMA_VERSION, "presets": records}
        encoded = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent,
                prefix=".experiment-presets-", suffix=".tmp", delete=False,
            ) as handle:
                temporary = Path(handle.name)
                handle.write(encoded)
                handle.flush()
            temporary.replace(self.path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink(missing_ok=True)
