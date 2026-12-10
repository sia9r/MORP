<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-UI-UX-V018-0001
-->

# MORP v0.18.0 — Dynamic GUI / UI / UX & Analytics

## Purpose and scope

v0.18.0 improves the web workspace around the research capabilities delivered in v0.17.0. It is a presentation and interaction increment: it does not change optimizer implementations, benchmark formulas, experiment planning semantics, job execution, analytics calculations, report generation or provenance verification contracts.

## Workspace shell

The shared navigation shell is extracted into reusable React components: `WorkspaceSidebar`, `WorkspaceToolbar`, `CommandPalette` and `OverviewMetrics`. The research-domain pages remain in the existing application module so their data contracts and workflow behavior are preserved in this UI-focused increment.

- Persistent `dark` and `light` theme preference, stored locally when browser storage is available.
- Persistent `en` and `fa` shell-language preference.
- English/Persian navigation labels, workspace labels and navigation chrome.
- Document `lang` and `dir` attributes follow the selected language; the app shell switches between LTR and RTL.
- Mobile navigation uses an off-canvas drawer, backdrop and explicit close action. Desktop retains a persistent sidebar.
- Running experiment status remains visible beside the Experiments navigation item.

## Quick navigation

- `Ctrl+K` or `⌘+K` opens the workspace quick switcher.
- The switcher filters the registered application pages by their page names.
- `Enter` opens the first matching page; selecting a row opens that page directly.
- `Escape` dismisses the switcher and mobile drawer.

## Overview dashboard

The overview shows live client-side inventory counts for registered algorithms, currently loaded benchmark functions, known benchmark suites and the current job status/progress. These are counts from the existing API-backed application state; they are not independent certification or coverage claims.

## Accessibility and responsive behavior

- Visible focus rings are provided for keyboard-operable controls.
- Navigation items expose `aria-current`; icon-only controls have accessible names.
- The quick switcher uses a dialog role and modal semantics.
- Reduced-motion preferences are respected.
- At narrow widths the sidebar becomes a drawer, topbar controls collapse, and overview metrics reflow to two columns.

## Localization boundary

The Persian switch localizes the workspace shell and navigation and changes the document direction to RTL. Page-specific scientific content, labels and forms are not yet fully translated in this release and remain English. The language switch is therefore a localization foundation, not a claim of complete Persian translation. The existing scientific notation, identifiers, API payloads, CSV headers and report schemas remain language-neutral.

## Theme boundary

The light theme styles the workspace shell, navigation, shared panels, common inputs, tables, overview metrics, analytics panels and provenance surfaces. Some specialized plots retain their dark plotting canvas so their data rendering remains consistent across themes.

## Compatibility

No backend route, request/response model, persisted experiment format, result archive schema or plugin contract was changed. The existing v0.17.0 experiment builder, CEC and benchmark explorer, engineering lab, research lab, statistics, analytics, ablation, reports and provenance flows remain in place.

## Known limitations

- Full page-by-page Persian translation is deferred.
- The light theme does not recolor every SVG plot canvas or every highly specialized legacy subcomponent.
- Browser storage may be unavailable in private/restricted contexts; in that case preferences remain active for the current session but are not persisted.
- This release does not add a general content search across experiment records; quick navigation searches workspace page names only.
