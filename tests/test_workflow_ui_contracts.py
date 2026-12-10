# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-WORKFLOW-UI-TESTS-V019-0001

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "apps/web/src/App.tsx").read_text(encoding="utf-8")
CHROME = (ROOT / "apps/web/src/components/WorkspaceChrome.tsx").read_text(encoding="utf-8")
CSS = (ROOT / "apps/web/src/style.css").read_text(encoding="utf-8")


def test_workflow_library_is_a_discoverable_workspace_page():
    assert '| "Workflows"' in CHROME
    assert '["Workflows", Workflow]' in APP
    assert 'view === "Workflows"' in APP


def test_workflow_library_supports_save_load_and_delete():
    assert 'POST' in APP and '"/experiments/presets"' in APP
    assert 'const loadWorkflow = (preset: WorkflowPreset)' in APP
    assert 'const deleteWorkflow = async (presetId: string)' in APP
    assert 'Load into Studio' in APP
    assert 'Save current design' in APP


def test_workflow_library_explains_revalidation_and_no_execution_on_save():
    assert 'Saving does not execute an experiment.' in APP
    assert 'revalidated against the current registries before execution' in APP


def test_workflow_library_has_responsive_and_light_theme_styles():
    assert '.workflow-layout' in CSS
    assert '@media(max-width:1050px){.workflow-layout{grid-template-columns:1fr}' in CSS
    assert '.theme-light .workflow-field' in CSS
