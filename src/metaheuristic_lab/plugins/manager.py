# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PLUGIN-MANAGER-V020-0001

"""Discover installed MORP entry-point plugins and manage their local activation policy.

Discovery reads package metadata only. Plugin code is imported only by the existing
algorithm/benchmark/engineering registries, and only when a plugin is enabled.
This manager deliberately does not install packages or accept executable uploads.
"""

from __future__ import annotations

import json
import tempfile
from importlib.metadata import EntryPoint, entry_points
from pathlib import Path
from threading import RLock
from typing import Any

PLUGIN_GROUPS: dict[str, str] = {
    "algorithms": "morp.algorithms",
    "benchmarks": "morp.benchmarks",
    "engineering": "morp.engineering",
}

PROJECT_ROOT = Path(__file__).resolve().parents[3]
_POLICY_SCHEMA = "1.0"


def _entry_points_for(group: str) -> list[EntryPoint]:
    try:
        found = entry_points(group=group)
    except TypeError:  # Python 3.10 compatibility
        found = entry_points().get(group, [])
    return sorted(list(found), key=lambda point: (point.name.casefold(), point.value.casefold()))


def _distribution_metadata(point: EntryPoint) -> tuple[str | None, str | None, str | None, str | None]:
    distribution = getattr(point, "dist", None)
    if distribution is None:
        return None, None, None, None
    try:
        metadata = distribution.metadata
        name = getattr(distribution, "name", None) or metadata.get("Name")
        version = getattr(distribution, "version", None)
        license_name = metadata.get("License")
        if not license_name:
            classifiers = metadata.get_all("Classifier") or []
            license_name = next(
                (item.rsplit("::", 1)[-1].strip() for item in classifiers
                 if item.startswith("License ::")),
                None,
            )
        summary = metadata.get("Summary")
        return name, version, license_name, summary
    except Exception:
        return None, None, None, None


class PluginManager:
    """Manage plugin activation without installing or evaluating plugin code."""

    def __init__(self, project_root: str | Path = PROJECT_ROOT) -> None:
        self.project_root = Path(project_root).resolve()
        self.path = self.project_root / "results" / "plugin_policy.json"
        self._lock = RLock()

    def list_plugins(self) -> list[dict[str, Any]]:
        with self._lock:
            policy = self._read_policy()
            rows: list[dict[str, Any]] = []
            for kind, group in PLUGIN_GROUPS.items():
                for point in _entry_points_for(group):
                    dist_name, dist_version, license_name, summary = _distribution_metadata(point)
                    key = self._policy_key(kind, point.name)
                    enabled = bool(policy.get(key, True))
                    rows.append({
                        "id": key,
                        "name": point.name,
                        "kind": kind,
                        "entry_point_group": group,
                        "entry_point": point.value,
                        "distribution": dist_name,
                        "version": dist_version,
                        "license": license_name,
                        "summary": summary,
                        "enabled": enabled,
                        "status": "enabled" if enabled else "disabled",
                        "activation": "local_policy",
                    })
            return rows

    def is_enabled(self, group: str, name: str) -> bool:
        kind = self._normalize_group(group)
        with self._lock:
            return bool(self._read_policy().get(self._policy_key(kind, name), True))

    def set_enabled(self, group: str, name: str, enabled: bool) -> dict[str, Any]:
        kind = self._normalize_group(group)
        if not isinstance(name, str) or not name.strip() or len(name) > 160:
            raise ValueError("Plugin name must contain 1 to 160 characters.")
        if not isinstance(enabled, bool):
            raise ValueError("Plugin enabled state must be a boolean.")
        with self._lock:
            matches = [point for point in _entry_points_for(PLUGIN_GROUPS[kind]) if point.name == name]
            if not matches:
                raise KeyError(f"No installed {kind} plugin named {name!r} was discovered.")
            if len(matches) > 1:
                raise ValueError(f"Plugin name {name!r} is ambiguous in group {kind!r}.")
            policy = self._read_policy()
            key = self._policy_key(kind, name)
            if enabled:
                policy.pop(key, None)  # Enabled is the default; keep the policy minimal.
            else:
                policy[key] = False
            self._write_policy(policy)
            row = next(item for item in self.list_plugins() if item["id"] == key)
            return row

    @staticmethod
    def _normalize_group(group: str) -> str:
        value = str(group).strip()
        if value in PLUGIN_GROUPS:
            return value
        reverse = {entry_point: kind for kind, entry_point in PLUGIN_GROUPS.items()}
        if value in reverse:
            return reverse[value]
        raise ValueError(f"Unsupported plugin group: {group!r}")

    @staticmethod
    def _policy_key(kind: str, name: str) -> str:
        return f"{kind}:{name}"

    def _read_policy(self) -> dict[str, bool]:
        if not self.path.exists():
            return {}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Plugin policy file cannot be read: {exc}") from exc
        if not isinstance(payload, dict) or payload.get("schema_version") != _POLICY_SCHEMA:
            raise ValueError("Plugin policy schema is unsupported or malformed.")
        disabled = payload.get("disabled", [])
        if not isinstance(disabled, list) or any(not isinstance(item, str) for item in disabled):
            raise ValueError("Plugin policy disabled list is malformed.")
        return {item: False for item in disabled}

    def _write_policy(self, policy: dict[str, bool]) -> None:
        disabled = sorted(key for key, enabled in policy.items() if not enabled)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema_version": _POLICY_SCHEMA, "disabled": disabled}
        encoded = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent,
                prefix=".plugin-policy-", suffix=".tmp", delete=False,
            ) as handle:
                temporary = Path(handle.name)
                handle.write(encoded)
                handle.flush()
            temporary.replace(self.path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink(missing_ok=True)


_DEFAULT_MANAGER = PluginManager()


def is_plugin_enabled(group: str, name: str) -> bool:
    """Return the persisted activation state; undisabled plugins remain enabled by default."""
    return _DEFAULT_MANAGER.is_enabled(group, name)
