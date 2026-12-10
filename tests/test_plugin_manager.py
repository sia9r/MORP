# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PLUGIN-MANAGER-TESTS-V020-0001

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import metaheuristic_lab.plugins.manager as manager_module
from metaheuristic_lab.plugins.manager import PluginManager


class FakeEntryPoint:
    def __init__(self, name: str, group: str, value: str = "sample:factory") -> None:
        self.name = name
        self.group = group
        self.value = value
        self.load_calls = 0
        self.dist = SimpleNamespace(
            name="sample-plugin",
            version="1.2.3",
            metadata={
                "Name": "sample-plugin",
                "Summary": "A sample MORP extension",
                "License": "Apache-2.0",
            },
        )

    def load(self):
        self.load_calls += 1
        return object()


def test_plugin_inventory_reads_metadata_without_importing_plugin_code(monkeypatch, tmp_path):
    point = FakeEntryPoint("sample", "morp.algorithms")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    manager = PluginManager(tmp_path)

    rows = manager.list_plugins()

    assert len(rows) == 1
    assert rows[0]["id"] == "algorithms:sample"
    assert rows[0]["enabled"] is True
    assert rows[0]["distribution"] == "sample-plugin"
    assert rows[0]["version"] == "1.2.3"
    assert rows[0]["license"] == "Apache-2.0"
    assert point.load_calls == 0


def test_plugin_activation_policy_persists_and_can_be_reenabled(monkeypatch, tmp_path):
    point = FakeEntryPoint("sample", "morp.algorithms")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    manager = PluginManager(tmp_path)

    disabled = manager.set_enabled("algorithms", "sample", False)
    assert disabled["enabled"] is False
    assert manager.is_enabled("morp.algorithms", "sample") is False
    assert manager.path.exists()

    enabled = manager.set_enabled("morp.algorithms", "sample", True)
    assert enabled["enabled"] is True
    assert manager.is_enabled("algorithms", "sample") is True


def test_plugin_manager_rejects_unknown_groups_and_uninstalled_plugins(monkeypatch, tmp_path):
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [])
    manager = PluginManager(tmp_path)
    with pytest.raises(ValueError):
        manager.set_enabled("unknown", "sample", False)
    with pytest.raises(KeyError):
        manager.set_enabled("algorithms", "not-installed", False)


def test_plugin_manager_api_changes_state_without_installing_packages(monkeypatch, tmp_path):
    import metaheuristic_lab.api as api_module

    point = FakeEntryPoint("sample", "morp.algorithms")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    monkeypatch.setattr(api_module, "plugin_manager", PluginManager(tmp_path))
    client = TestClient(api_module.app)

    response = client.post("/api/v1/plugins/state", json={
        "group": "algorithms", "name": "sample", "enabled": False,
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["plugin"]["enabled"] is False
    assert payload["effective_from"] == "next registry discovery"
    assert "not installed or removed" in payload["note"]
    assert point.load_calls == 0

    missing = client.post("/api/v1/plugins/state", json={
        "group": "benchmarks", "name": "missing", "enabled": False,
    })
    assert missing.status_code == 404


def test_disabled_algorithm_plugin_is_not_imported_by_registry(monkeypatch, tmp_path):
    import metaheuristic_lab.algorithms.registry as registry_module

    point = FakeEntryPoint("sample", "morp.algorithms")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [point])
    manager = PluginManager(tmp_path)
    manager.set_enabled("algorithms", "sample", False)
    monkeypatch.setattr(manager_module, "_DEFAULT_MANAGER", manager)

    registry = registry_module.get_algorithm_registry()
    assert "sample" not in registry.names()
    assert registry.plugin_diagnostics[-1]["status"] == "disabled"
    assert point.load_calls == 0


def test_disabled_benchmark_plugin_is_not_imported_by_registry(monkeypatch, tmp_path):
    import metaheuristic_lab.benchmarks.registry as registry_module

    point = FakeEntryPoint("sample-suite", "morp.benchmarks")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [point])
    manager = PluginManager(tmp_path)
    manager.set_enabled("benchmarks", "sample-suite", False)
    monkeypatch.setattr(manager_module, "_DEFAULT_MANAGER", manager)

    registry = registry_module.get_benchmark_registry(3, include_opfunu=False)
    assert "sample-suite" not in registry
    assert registry_module.get_benchmark_plugin_diagnostics()[-1]["status"] == "disabled"
    assert point.load_calls == 0


def test_disabled_engineering_plugin_is_not_imported_by_registry(monkeypatch, tmp_path):
    import metaheuristic_lab.engineering.registry as registry_module

    point = FakeEntryPoint("sample-engineering", "morp.engineering")
    monkeypatch.setattr(manager_module, "entry_points", lambda **kwargs: [point] if kwargs.get("group") == point.group else [])
    monkeypatch.setattr(registry_module, "entry_points", lambda **kwargs: [point])
    manager = PluginManager(tmp_path)
    manager.set_enabled("engineering", "sample-engineering", False)
    monkeypatch.setattr(manager_module, "_DEFAULT_MANAGER", manager)

    registry = registry_module.get_engineering_registry()
    assert registry.plugin_diagnostics[-1]["status"] == "disabled"
    assert point.load_calls == 0
