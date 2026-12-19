// SPDX-FileCopyrightText: 2026 sia9r
// SPDX-License-Identifier: Apache-2.0
// MORP-Project: MORP
// MORP-File-ID: MORP-FILE-UI-WORKSPACE-CHROME-V018

import type { LucideIcon } from "lucide-react";
import { tr, type AppLocale } from "../i18n";
import {
  Activity, Atom, BrainCircuit, Boxes, ChevronRight, Command, Database, Github, Languages, Menu,
  Moon, Search, Sparkles, Sun, X,
} from "lucide-react";

export type WorkspacePage =
  | "Overview" | "Experiments" | "Algorithms" | "Benchmarks" | "Engineering"
  | "Research Lab" | "Algorithm Studio" | "Statistics" | "Analytics" | "Ablation" | "Reports" | "Research Operations" | "Provenance" | "Workflows" | "Plugins";
export type WorkspaceLocale = "en" | "fa";
export type WorkspaceTheme = "dark" | "light";
export type WorkspaceNavItem = {
  id: WorkspacePage;
  label: string;
  icon: LucideIcon;
  live?: boolean;
};

type SidebarProps = {
  navItems: WorkspaceNavItem[];
  activePage: WorkspacePage;
  locale: WorkspaceLocale;
  version: string;
  author: string;
  onNavigate: (page: WorkspacePage) => void;
  onClose: () => void;
};

export function WorkspaceSidebar({
  navItems, activePage, locale, version, author, onNavigate, onClose,
}: SidebarProps) {
  return (
    <aside className="sidebar" aria-label={locale === "fa" ? "ناوبری اصلی" : "Primary navigation"}>
      <div className="brand">
        <div className="brand-mark"><Atom size={22}/></div>
        <div><b>MORP</b><small>{locale === "fa" ? "پژوهش بهینه‌سازی" : "OPTIMIZATION RESEARCH"}</small></div>
        <button className="mobile-sidebar-close" onClick={onClose} aria-label={tr("Close menu", locale)}><X size={18}/></button>
      </div>
      <div className="workspace-chip"><span className="live-dot"/> {locale === "fa" ? "فضای کاری محلی" : "LOCAL WORKSPACE"} <span className="version">v{version}</span></div>
      <div className="nav-label">{locale === "fa" ? "فضای پژوهش" : "WORKSPACE"}</div>
      <nav>
        {navItems.map(item => (
          <button key={item.id} className={`nav-item ${activePage === item.id ? "active" : ""}`}
            onClick={() => onNavigate(item.id)} aria-current={activePage === item.id ? "page" : undefined} title={item.label}>
            <item.icon size={17} aria-hidden="true"/><span>{item.label}</span>
            {item.live && <i className="nav-live" aria-label={locale === "fa" ? "آزمایش در حال اجرا" : "Experiment running"}/> }
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        <div className="sidebar-note"><Sparkles size={15}/><span>{locale === "fa" ? <>طراحی‌شده برای بازتولیدپذیری.<br/>شواهد، نه فرضیات.</> : <>Reproducible by design.<br/>Evidence over assumptions.</>}</span></div>
        <a className="github-link" href="https://github.com/sia9r/MORP" target="_blank" rel="noreferrer">
          <Github size={15}/> {locale === "fa" ? "مخزن گیت‌هاب" : "GitHub repository"} <ChevronRight size={14}/>
        </a>
        <small>© 2026 {author}</small>
      </div>
    </aside>
  );
}

type ToolbarProps = {
  pageLabel: string;
  status: string;
  theme: WorkspaceTheme;
  locale: WorkspaceLocale;
  onToggleTheme: () => void;
  onToggleLocale: () => void;
  onOpenPalette: () => void;
  onOpenMobileNav: () => void;
};

export function WorkspaceToolbar({
  pageLabel, status, theme, locale, onToggleTheme, onToggleLocale,
  onOpenPalette, onOpenMobileNav,
}: ToolbarProps) {
  return (
    <header className="topbar">
      <div className="topbar-leading">
        <button className="mobile-menu-button" onClick={onOpenMobileNav}
          aria-label={locale === "fa" ? "باز کردن منو" : "Open navigation"}><Menu size={19}/></button>
        <div className="breadcrumbs">MORP <ChevronRight size={13}/> <b>{pageLabel}</b></div>
      </div>
      <div className="topbar-actions">
        <button className="command-trigger" onClick={onOpenPalette} aria-label={tr("Open quick navigation", locale)}>
          <Search size={14}/><span>{locale === "fa" ? "رفتن به بخش" : "Jump to"}</span><kbd>Ctrl K</kbd>
        </button>
        <button className="toolbar-icon-button" onClick={onToggleTheme}
          title={tr(theme === "dark" ? "Switch to light theme" : "Switch to dark theme", locale)}
          aria-label={tr(theme === "dark" ? "Switch to light theme" : "Switch to dark theme", locale)}>
          {theme === "dark" ? <Sun size={16}/> : <Moon size={16}/>}
        </button>
        <button className="toolbar-locale-button" onClick={onToggleLocale} title={tr("Switch interface language", locale)}>
          <Languages size={15}/><span>{locale === "en" ? "FA" : "EN"}</span>
        </button>
        <div className={`api-status ${status === "API connected" ? "ok" : "offline"}`}><span/> {tr(status, locale)}</div>
      </div>
    </header>
  );
}

type CommandPaletteProps = {
  open: boolean;
  query: string;
  navItems: WorkspaceNavItem[];
  locale: WorkspaceLocale;
  onQueryChange: (value: string) => void;
  onNavigate: (page: WorkspacePage) => void;
  onClose: () => void;
};

export function CommandPalette({
  open, query, navItems, locale, onQueryChange, onNavigate, onClose,
}: CommandPaletteProps) {
  if (!open) return null;
  const matches = navItems.filter(item => item.label.toLowerCase().includes(query.trim().toLowerCase()));
  return (
    <div className="command-overlay" onMouseDown={event => { if (event.target === event.currentTarget) onClose(); }}>
      <section className="command-dialog" role="dialog" aria-modal="true"
        aria-label={locale === "fa" ? "ناوبری سریع" : "Quick navigation"}>
        <div className="command-dialog-search">
          <Search size={17}/>
          <input autoFocus value={query} onChange={event => onQueryChange(event.target.value)}
            placeholder={locale === "fa" ? "نام بخش را جست‌وجو کنید..." : "Search workspace pages..."}
            onKeyDown={event => { if (event.key === "Enter" && matches[0]) onNavigate(matches[0].id); }}/>
          <kbd>ESC</kbd>
        </div>
        <div className="command-dialog-list">
          {matches.map(item => <button key={item.id} onClick={() => onNavigate(item.id)}>
            <item.icon size={16}/><span>{item.label}</span><ChevronRight size={14}/>
          </button>)}
          {matches.length === 0 && <p className="command-empty">{tr("No matching workspace page.", locale)}</p>}
        </div>
        <div className="command-dialog-footer"><span><Command size={12}/> Ctrl / ⌘ + K</span><span>{locale === "fa" ? "برای بستن Escape را بزنید" : "Esc to close"}</span></div>
      </section>
    </div>
  );
}

type OverviewMetricsProps = {
  algorithmCount: number;
  benchmarkCount: number;
  suiteCount: number;
  job: { status: string; completed_runs: number; total_runs: number } | null;
};

export function OverviewMetrics({ algorithmCount, benchmarkCount, suiteCount, job, locale = "en" }: OverviewMetricsProps & { locale?: AppLocale }) {
  return (
    <div className="overview-metrics" aria-label={tr("Platform inventory", locale)}>
      <article><span><BrainCircuit size={15}/> {tr("REGISTERED ALGORITHMS", locale)}</span><b>{algorithmCount}</b><small>{tr("Discoverable optimizers", locale)}</small></article>
      <article><span><Boxes size={15}/> {tr("EXECUTABLE FUNCTIONS", locale)}</span><b>{benchmarkCount}</b><small>{tr("Loaded benchmark functions", locale)}</small></article>
      <article><span><Database size={15}/> {tr("BENCHMARK SUITES", locale)}</span><b>{suiteCount}</b><small>{tr("Known suite providers", locale)}</small></article>
      <article><span><Activity size={15}/> {tr("CURRENT JOB", locale)}</span><b>{job ? tr(job.status, locale).toUpperCase() : tr("READY", locale)}</b><small>{job ? `${job.completed_runs}/${job.total_runs} ${locale === "fa" ? "اجرا تکمیل شد" : "runs completed"}` : tr("No active experiment selected", locale)}</small></article>
    </div>
  );
}
