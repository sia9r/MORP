# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-UI-UX-TESTS-V018-0001

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "apps/web/src/App.tsx").read_text(encoding="utf-8")
CSS = (ROOT / "apps/web/src/style.css").read_text(encoding="utf-8")
CHROME = (ROOT / "apps/web/src/components/WorkspaceChrome.tsx").read_text(encoding="utf-8")


def test_workspace_preferences_are_persisted_and_restore_document_direction():
    assert 'localStorage.setItem("morp-theme", theme)' in APP
    assert 'localStorage.setItem("morp-locale", locale)' in APP
    assert 'document.documentElement.dir = locale === "fa" ? "rtl" : "ltr"' in APP


def test_quick_switcher_supports_keyboard_open_enter_and_escape():
    assert 'event.key.toLowerCase() === "k"' in APP
    assert 'event.key === "Escape"' in APP
    assert 'event.key === "Enter" && matches[0]' in CHROME
    assert 'role="dialog" aria-modal="true"' in CHROME


def test_navigation_exposes_current_page_and_accessible_controls():
    assert 'aria-current={activePage === item.id ? "page" : undefined}' in CHROME
    assert 'aria-label={locale === "fa" ? "ناوبری اصلی" : "Primary navigation"}' in CHROME
    assert 'aria-label={tr(theme === "dark" ? "Switch to light theme" : "Switch to dark theme", locale)}' in CHROME


def test_mobile_navigation_is_an_off_canvas_drawer_with_backdrop():
    assert 'className="mobile-nav-backdrop"' in APP
    assert 'className="mobile-sidebar-close"' in CHROME
    assert '.app-shell.nav-open .sidebar' in CSS
    assert '.app-shell[dir="rtl"].nav-open .sidebar' in CSS


def test_light_theme_and_reduced_motion_styles_exist():
    assert '.theme-light.app-shell' in CSS
    assert '.theme-light .panel' in CSS
    assert '@media(prefers-reduced-motion:reduce)' in CSS


def test_overview_inventory_cards_use_live_registry_and_job_state():
    assert 'REGISTERED ALGORITHMS' in CHROME
    assert 'algorithmCount' in CHROME
    assert 'benchmarkCount' in CHROME
    assert 'suiteCount' in CHROME
    assert 'job.completed_runs' in CHROME
    assert '<OverviewMetrics' in APP


def test_workspace_chrome_is_extracted_into_reusable_components():
    assert 'export function WorkspaceSidebar' in CHROME
    assert 'export function WorkspaceToolbar' in CHROME
    assert 'export function CommandPalette' in CHROME
    assert 'export function OverviewMetrics' in CHROME
    assert 'from "./components/WorkspaceChrome"' in APP


def test_persian_translation_covers_scientific_workspaces_and_rtl_layout():
    I18N = (ROOT / "apps/web/src/i18n.ts").read_text(encoding="utf-8")
    assert "localizeNode(appContent, locale)" in APP
    assert '"Choose algorithms": "انتخاب الگوریتم‌ها"' in I18N
    assert '"Benchmark & CEC": "بنچمارک و CEC"' in I18N
    assert '"Statistical Lab": "آزمایشگاه آمار"' in I18N
    assert '[dir="rtl"] .page-content' in CSS
    assert 'html[lang="fa"]' in CSS


def test_cec_catalog_years_are_selected_by_default_and_partial_status_is_visible():
    assert 'const DEFAULT_CEC_YEARS = [2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021, 2022]' in APP
    assert '["classical", ...DEFAULT_CEC_YEARS.map(year => `cec-${year}`)]' in APP
    assert 'suite.status === "partial"' in APP
    assert 'item.status === "partial"' in APP
