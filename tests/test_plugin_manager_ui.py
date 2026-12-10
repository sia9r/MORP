# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PLUGIN-MANAGER-UI-TESTS-V020-0001

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "apps/web/src/App.tsx").read_text(encoding="utf-8")
CHROME = (ROOT / "apps/web/src/components/WorkspaceChrome.tsx").read_text(encoding="utf-8")
CSS = (ROOT / "apps/web/src/style.css").read_text(encoding="utf-8")


def test_plugin_manager_is_a_discoverable_workspace_page():
    assert '| "Plugins"' in CHROME
    assert '["Plugins", Plug]' in APP
    assert 'view === "Plugins"' in APP


def test_plugin_manager_loads_inventory_and_updates_activation_state():
    assert 'api<PluginManagerResponse>("/plugins")' in APP
    assert 'api<{ plugin: PluginRecord; note: string }>("/plugins/state"' in APP
    assert 'setPluginActivation(plugin)' in APP


def test_plugin_manager_explains_local_and_non_installing_security_boundary():
    assert "does not install or remove Python packages" in APP
    assert "Already-running jobs are not interrupted" in APP
    assert "مدیریت افزونه‌ها" in APP


def test_plugin_manager_surfaces_provider_and_cec_suite_availability():
    assert "benchmark_suites: PluginSuiteRecord[]" in APP
    assert "pluginSuites.map(suite" in APP
    assert "Benchmark & CEC Providers" in APP
    assert "suite.install_hint" in APP


def test_plugin_manager_has_responsive_light_theme_styles():
    assert ".plugin-manager-summary" in CSS
    assert "@media(max-width:720px){.plugin-card" in CSS
    assert "@media(max-width:720px){.plugin-suite-grid" in CSS
    assert ".theme-light .plugin-manager-summary" in CSS
