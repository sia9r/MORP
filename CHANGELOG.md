<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-890AED548D8D944A
-->

# Changelog

## 1.0.0 — Unified Research Optimization Platform

- Consolidated the planned v0.21–v0.26 integration work into a single release identity.
- Added Pareto quality indicators: exact 1-D/2-D hypervolume, seeded Monte-Carlo hypervolume for 3+ objectives with standard error and an approximate 95% interval, GD, IGD, additive epsilon, spacing and coverage.
- Added `/api/v1/optimization/multiobjective/run` as the unified multiobjective route while retaining the legacy engineering route.
- Added `/api/v1/optimization/multiobjective/metrics` for explicit approximation/reference-front analysis.
- Added binary-aware uniform crossover and bit-flip mutation to NSGA-II; fixed the zero-mutation-probability handling and validated distribution indices.
- Preserved prior APIs and the existing engineering, workflow, plugin, CEC-provider, reporting and experiment modules.
- Limitations: no native multiobjective CEC provider/data is bundled; external CEC suites remain optional. Monte-Carlo hypervolume is an estimate, not an exact value. Full browser E2E and external CI require an environment with installed web dependencies and a CI runner.
- Maintenance follow-up: added the missing React 18 type packages required by the TypeScript JSX build.
- Added Windows, macOS and Linux one-click launchers. The shared launcher creates a project-local Python environment, installs Python/npm dependencies on first launch or after manifest changes, waits for API/frontend readiness, opens the browser and stops service process trees on shutdown.
- Updated release packaging to preserve executable permissions for shell-based launchers.
- Added a first-run CEC provider offer to the one-click launcher. After explicit user approval, it installs the pinned OPFUNU-core provider into MORP's isolated `.venv` through the declared `cec` extra; the provider remains a separately downloaded GPL-3.0-only third-party package and is not vendored in the MORP archive.
- The Benchmark & CEC Explorer now selects all provider-documented years by default (2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022). Suite diagnostics distinguish complete provider load from partial dimension/function compatibility; skipped functions are counted instead of being hidden behind a generic `available` status.
- Expanded Persian localization from the workspace shell to the scientific pages, forms, status labels, chart controls, reports, analytics, engineering and research workspaces; added RTL layout adjustments while retaining English names for algorithms, identifiers and formulas.
- Added `THIRD_PARTY_NOTICES.md` with OPFUNU-core licensing and citation details. CEC scope remains limited to provider-documented, compatible continuous scalar single-objective functions; this does not claim every CEC year or multiobjective/constrained/discrete track.
- Python regression validation: 441 tests passed. TypeScript/TSX syntax transpilation passed for the changed frontend files. Full `npm install`/`npm run build`, a live first-run provider installation and live CEC catalog audit still require a network-enabled Windows environment before publishing.

## 0.20.0 — Plugin Ecosystem & Provider Manager

- Added a unified, metadata-only inventory for installed `morp.algorithms`, `morp.benchmarks` and `morp.engineering` entry points, including distribution, version, declared license and entry-point target where available.
- Added a persistent local activation policy under `results/plugin_policy.json`; third-party plugins remain enabled by default for backward compatibility, while disabled plugins are skipped before their entry-point target is imported.
- Added API inventory and enable/disable endpoints. State changes apply on the next registry discovery; already-running jobs are not interrupted.
- Added engineering extension diagnostics to the unified plugin inventory and retained the existing algorithm/benchmark plugin diagnostics and benchmark suite catalog.
- Added a responsive Plugin Manager workspace page with installed/enabled/disabled counts, package metadata, activation controls, dynamic benchmark/CEC provider availability, function counts, provider versions/license notes, English/Persian core copy and light/dark styling.
- Deliberately did not add in-app package installation, arbitrary source upload or executable code editing. Python package installation remains an operator-managed environment action.
- Added tests for metadata-only discovery, persistent policy, enable/disable behavior across all three registry groups, API controls and UI contracts.
- Preserved the existing algorithm, benchmark, engineering and experiment execution contracts.

## 0.19.0 — Reusable Research Workflow Library

- Added a versioned JSON-only experiment preset store with atomic persistence under `configs/experiment_presets.json`.
- Added create, list, retrieve, update and delete API endpoints for saved experiment workflows.
- Validated saved configurations through the live algorithm registry, parameter schemas, benchmark availability, dimension constraints and the same experiment planner used before execution.
- Added a Workflow Library page to the web workspace for saving the current Experiment Studio configuration, browsing saved workflows, loading a workflow back into the builder and deleting entries.
- Added workflow descriptions, bounded tags, duplicate-name checks, stable IDs and schema version metadata.
- Kept workflow files separate from results and source code; no user-supplied Python or executable payload is stored or evaluated.
- Added unit and API regression tests for persistence, CRUD behavior, malformed IDs, duplicate names, finite JSON values and invalid experiment selections.
- Preserved the v0.17 experiment execution contract and v0.18 responsive workspace shell.

## 0.18.0 — Dynamic GUI / UI / UX & Analytics

- Extracted reusable `WorkspaceSidebar`, `WorkspaceToolbar`, `CommandPalette` and `OverviewMetrics` React components for the shared application chrome.
- Added persistent light/dark workspace themes with a light-surface treatment for the primary navigation, panels, controls, tables, analytics and provenance views.
- Added an English/Persian workspace language switch, translated navigation and workspace chrome, and document-level RTL/LTR direction switching. Domain-specific page copy remains English in this increment; full page-by-page Persian localization is not claimed.
- Reworked the mobile navigation into an accessible off-canvas drawer with a backdrop and explicit close control rather than a permanently collapsed icon rail.
- Added a keyboard-accessible quick navigation palette, opened with Ctrl/⌘+K, with page search and Escape dismissal.
- Added live inventory cards to the overview for registered algorithms, loaded benchmark functions, known suites and the current experiment job.
- Improved focus visibility, reduced-motion handling, keyboard labels and responsive workspace spacing without changing research API or execution contracts.
- Retained all existing algorithm, benchmark, engineering, experiment, analytics, reporting and provenance workflows from v0.17.0.

## 0.17.0 — Universal Experiment Builder

- Added a server-side experiment planner that expands the selected algorithms, benchmark functions and dimensions into an explicit compatibility-checked matrix before execution.
- Added multi-dimension execution to the existing deterministic batch runner while retaining the legacy single-dimension request contract.
- Added dimension-aware run and convergence records, summaries, progress events and analytics grouping so results from different dimensions are never pooled as if they were the same benchmark condition.
- Added per-algorithm schema-typed parameter overrides (numeric, boolean, string and select) validated against built-in or plugin-declared parameter schemas; saved profiles remain supported and may be overridden per experiment.
- Added `/api/v1/experiments/plan` for preflight preview and compatibility diagnostics, and made both synchronous and background execution routes reject invalid or over-budget plans before launching work.
- Added Experiment Studio dimension-set entry, per-algorithm parameter controls, server-validated matrix preview and live dimension monitoring.
- Added regression coverage for matrix expansion, dimension-aware execution/analytics, parameter validation and planning API behavior.
- Retained the existing single-objective continuous `ContinuousProblem` execution boundary; multiobjective/discrete CEC Tracks and the separate constrained engineering solver are not silently treated as compatible with this runner.

## 0.16.0 — CEC & Multi-Benchmark Explorer

- Extended benchmark suite status with dynamically discovered `morp.benchmarks` plugin suites, actual function counts and declared provider/license metadata.
- Added repeated suite, Function ID and Track filters plus landscape, separability, tag and text filters to benchmark discovery.
- Extended `/api/v1/cec/catalog` with Function ID, provider-declared Track, tag and text filters, per-year function counts and discovered Function IDs.
- Added `include_cec=false` to benchmark discovery for built-in/plugin-only catalog loading without optional CEC provider discovery.
- Upgraded the web Function Explorer to a multi-suite Benchmark & CEC Explorer with CEC year selection, dynamic suite cards, metadata-driven landscape/separability filters and provider-declared Track filters.
- Added per-function add/remove selection for the existing Experiment Studio while keeping landscape comparison as a separate action.
- Preserved the existing experiment-job request and execution contracts; persisted universal experiment plans and Track-specific multiobjective/discrete CEC execution remain future work.
- Added API, plugin-suite and CEC metadata-filter regression tests and bilingual v0.16 documentation.

## 0.15.0 — Dynamic Registry & Metadata Foundation

- Added a shared namespaced tag taxonomy and metadata helpers for algorithms, continuous benchmarks and engineering problems.
- Extended algorithm registry records with capability descriptors, safe parameter schemas, normalized tags and source metadata.
- Enabled algorithm entry-point plugins to declare tags, capabilities and JSON-safe parameter schemas through `morp_metadata`.
- Added validation for plugin parameter keys, types, defaults, ranges, select options and JSON-safe metadata; no executable code is accepted through schemas.
- Added stable benchmark IDs, suite IDs, tag sources, CEC year/function identifiers and optional provider-declared track metadata.
- Made CEC landscape and separability classification conservative when provider attributes are missing; no hybrid/composition or non-separable status is guessed from absent metadata.
- Added selective CEC-year discovery and `/api/v1/cec/catalog`, `/api/v1/metadata/tags` and `/api/v1/registry/overview` endpoints.
- Added tag and text filters to algorithm and benchmark discovery endpoints while retaining existing response fields.
- Added shared tags and capability metadata to engineering problem records.
- Added metadata/registry/API regression tests and updated bilingual documentation and release validation.
- Removed obsolete `start.bat` and `start.sh` launchers; the Python launcher remains the single supported entry point.

## 0.14.0 — Advanced Engineering & Power-System Benchmarks

- Expanded the built-in engineering registry from eight to thirteen executable formulations.
- Added I-Beam Design with a published deflection/area model and an MORP multiobjective area-versus-deflection view.
- Added the mixed-integer Multi-Disc Clutch Brake benchmark with pressure, pressure-velocity, surface-speed, stack-height, torque-capacity and stopping-time constraints; added an MORP mass-versus-stopping-time Pareto view.
- Added the four-variable Piston Lever Design benchmark with force-balance, moment and geometric constraints.
- Added a smooth three-unit 850 MW Economic Load Dispatch model with a KKT reference and a non-convex valve-point variant without a false global-optimum claim.
- Added `morp-engineering-audit` with JSON/Markdown reports and a SHA-256/Merkle provenance manifest.
- Added nine feasible/best-known reference-design checks and regression tests for all five new models.
- Regenerated the engineering catalog JSON, updated bilingual README and architecture documentation, and added the v0.14 equation/reference/limitations guide.
- Updated release packaging requirements and CI to run the engineering catalog audit before building the v0.14 release ZIP.
- Explicitly documented that full AC/DC OPF, TEMA heat-exchanger rating, chemical process synthesis and finite-element optimization are not included in this release.

## 0.13.0 — CEC & Engineering Benchmark Expansion

- Expanded the optional OPFUNU-compatible CEC adapter to the 11 provider-documented competition years: 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022.
- Added the optional `cec` extra for `opfunu-core==2026.0`; the GPL-3.0-only provider remains external and is not bundled into MORP.
- Hardened CEC class discovery, global-optimum candidate matching, provider metadata, bounds validation and per-function skip diagnostics.
- Added `morp-cec-audit` for seeded finite-evaluation, bounds, repeatability and provider-reference integration checks, with explicit partial-coverage reporting.
- Expanded the built-in engineering registry from six to eight executable models with Gear Train Design and Tubular Column Design.
- Added an exhaustive discrete-domain Gear Train reference and a feasible active-constraint Tubular Column reference candidate for the exact documented constants.
- Regenerated the engineering catalog JSON, added bilingual CEC/engineering documentation, and expanded the API suite-status and engineering problem listings.
- Added regression tests for all 11 CEC year identifiers, provider vector selection, CEC audit behavior, and the two new engineering models.
- Added a dedicated CI job to install the optional CEC provider and publish a CEC integration-audit artifact; external provider results remain subject to the CI run.

## 0.12.0 — Final Validation & Publication Readiness

- Added a repeatable release audit CLI covering declared optima for all built-in classical benchmarks.
- Added an 8 × 17 optimizer/benchmark contract matrix for exact NFE, bounds, finite objective values, convergence invariants and result identity.
- Added same-seed repeatability checks on three representative benchmarks per built-in optimizer.
- Added machine-readable JSON/Markdown audit reports with SHA-256/Merkle provenance.
- Added deterministic ZIP release packaging, SHA-256 sidecars and archive safety/version validation.
- Added tests for all built-in optimum vectors, optimizer/benchmark pairs, repeatability and release packaging security.
- Expanded CI to Python 3.10–3.13 across Linux, Windows and macOS, with a release-audit/package artifact job.
- Added the v0.12 release audit protocol and final validation documentation.

## 0.11.0 — Advanced Experimental Research

- Added a general Research Lab engine for algorithm-parameter sensitivity studies, bounded candidate tuning, two-factor interaction designs, generic configuration ablation and seed robustness.
- Added deterministic shared-seed protocols and per-task atomic checkpoints with configuration-hash-verified resume.
- Added bounded 1–16 thread workers to standard batch experiments, PSO ablation jobs and Research Lab studies.
- Added percentile-bootstrap confidence intervals for group means and paired mean differences.
- Added paired Cohen's dz and Hedges' gz, independent-sample Cohen's d/Hedges' g helpers and Wilcoxon rank-biserial effect reporting.
- Extended archived Analytics JSON, Markdown and GUI tables with confidence intervals and standardized paired effects.
- Added Research API create/status/resume endpoints and a dedicated Research Lab GUI.
- Added study design, statistical interpretation and release validation documentation.
- Added tests for all five research designs, deterministic parallel results, checkpoint interruption/resume, configuration drift, inference helpers and API provenance.

## 0.10.0 — Engineering Optimization Lab

- Replaced the engineering roadmap placeholder with six executable constrained engineering design formulations.
- Added real, integer, binary and stepped-discrete design-variable types with deterministic bound and grid repair.
- Added explicit inequality/equality constraint semantics, per-constraint scales, raw residuals and normalized total violation.
- Connected constrained engineering models to the existing optimizer registry through an inspectable penalty adapter.
- Added static, adaptive and death-penalty constraint handling strategies.
- Added NSGA-II with feasibility-first constraint domination, non-dominated sorting, crowding distance, simulated binary crossover and polynomial mutation.
- Added a welded-beam cost-versus-tip-deflection multiobjective formulation.
- Added a restricted mathematical-expression parser for user-defined engineering objectives and constraints; arbitrary Python execution is not permitted.
- Added Engineering API endpoints for catalog discovery, problem detail, single-objective solving, Pareto search and persistent custom problems.
- Added engineering result archives with SHA-256/Merkle provenance manifests.
- Added the Engineering Optimization Lab GUI, constraint audit, Pareto visualization and custom problem editor.
- Added regression and API tests for engineering formulas, variable repair, constraint evaluation, custom expression safety, solver integration and NSGA-II.
- Recorded the heuristic and formulation limitations in the engineering documentation and release validation report.

## 0.9.0 — Algorithm & Benchmark Ecosystem

- Expanded the built-in optimizer registry to eight methods: Random Search, PSO, DE/rand/1/bin, GWO, WOA, ABC, real-coded GA and SA.
- Added deterministic implementations with exact NFE budgets, bounded search handling, run metadata and convergence traces for five new optimizers.
- Added validated numerical parameter profiles for every built-in optimizer that exposes a safe parameter schema.
- Expanded the classical benchmark registry from five to 17 executable functions with reference optimum vectors, bounds and explorer metadata.
- Added Python entry-point discovery for third-party algorithms (`morp.algorithms`) and benchmark providers (`morp.benchmarks`).
- Added optional OPFUNU adapter for CEC 2005, 2014, 2017, 2019, 2020 and 2022 when the external provider is installed and compatible with the requested dimension.
- Added benchmark suite availability and plugin diagnostics API endpoints.
- Extended Function Explorer with suite/provider availability and third-party license disclosure.
- Added ecosystem, plugin-contract, CEC-provider and scientific-limitation documentation.
- Added a release validation record distinguishing executed checks from pending frontend, lint, live CEC and cross-platform CI checks.
- Added regression tests for all built-in algorithms, classical reference optima, plugin discovery and the mocked OPFUNU adapter.
- OPFUNU is not bundled or installed by MORP; its GPL-3.0 license and citation requirements remain separate. Live OPFUNU/CEC execution was not performed in this build environment.

## 0.8.0 — ProofMark & Research Report Studio

- Added an operational report-generation module that converts completed, integrity-verified experiment archives into print-ready PDF reports.
- Added visible diagonal PDF watermarking, report-ID footers, PDF metadata and an embedded QR proof payload.
- Added `report.proof.json` with source experiment Merkle root, source manifest digest, final PDF SHA-256 and QR digest.
- Added a detached provenance manifest for each report package, with optional Ed25519 signing.
- Added report verification for PDF, QR and report-folder integrity.
- Added PNG/JPEG ProofMark utility with visible overlay and non-rendered metadata marker.
- Added `morp-report` CLI and report-generation, verification and download API endpoints.
- Added a Research Report Studio view to the local web interface.
- Added report-generation, tamper-detection and image-marking tests.
- Documented watermark limitations; PAdES, C2PA, PDF/A and hosted verification are not claimed in this release.


## 0.7.0 — Provenance & Ownership Core

- Added SPDX copyright and Apache-2.0 identifiers plus deterministic MORP-File-ID markers to comment-capable project files, with REUSE DEP5 fallback coverage for non-commentable formats.
- Added SHA-256 per-file digests and a path-bound Merkle-root manifest for project snapshots and experiment outputs.
- Added automatic `provenance.json` generation for every new experiment result folder.
- Added verification for changed, missing and unexpected experiment artifacts.
- Added optional Ed25519 key generation, detached manifest signing and trusted-public-key verification.
- Added `morp-provenance` command-line tooling and a provenance coverage audit.
- Added a Provenance Center to the web interface with live project fingerprint and experiment verification history.
- Analytics-derived files refresh an existing provenance manifest; legacy experiment folders remain explicitly untracked.
- Documented manifest exclusions, signature trust, private-key handling and integrity limitations.

## 0.6.0 — Experiment Analytics & PSO Component Ablation

- Added normalized population-diversity traces for PSO and DE; Random Search explicitly reports diversity as not applicable.
- Added a documented diversity definition based on mean normalized Euclidean distance to the population centroid.
- Added aligned mean/median convergence curves with interquartile summaries across independent runs.
- Added per-benchmark descriptive ranks and overall average ranks.
- Added paired Wilcoxon comparisons matched by seed, rank-biserial effect sizes, and within-benchmark Holm correction.
- Added Friedman omnibus tests using seeds common to every algorithm in a benchmark.
- Added on-demand `analytics.json` and `analysis_report.md` artifacts for completed experiments.
- Added a PSO component-ablation job with baseline, no-inertia, no-cognitive and no-social variants.
- Added explicit ablation design snapshots and a web-based Analytics and Ablation workspace.
- Added a standalone Holm-adjustment API endpoint and tests for analytics, diversity and ablation workflows.
- The ablation module is intentionally scoped to the current global-best PSO implementation; generic algorithm ablation is not claimed.

## 0.5.0 — Algorithm Explorer, Designer & Cross-platform Launcher

- Added algorithm metadata for Random Search, canonical global-best PSO and DE/rand/1/bin.
- Added mathematical update equations, explanatory update rules, pseudocode and computational-work notes.
- Added a browser-based parameter editor for the exposed PSO and DE parameters.
- Added local create/update/delete operations for named numerical parameter profiles.
- Saved profiles are selectable in Experiment Studio and their parameter snapshots are archived in experiment configuration and run-level CSV outputs.
- Profile validation uses explicit numeric parameter schemas; browser-entered Python source is never executed.
- Added a single cross-platform Python launcher via `python -m metaheuristic_lab` or the `morp` console command.
- Removed OS-specific `start.bat` and `start.sh` as primary launch instructions.
- Added tests for algorithm metadata, parameter validation, profile persistence and profile-backed experiments.

## 0.4.0 — Benchmark & Function Explorer

- Added mathematical equations and descriptive metadata for the five executable classical functions.
- Added benchmark properties: landscape type, separability, convexity, smoothness and known optimum location.
- Added a dimension-aware 2D slice endpoint with remaining coordinates fixed at the known optimum coordinate.
- Added 2D heatmap and projected 3D surface visualizations to the local web interface.
- Added surface rotation control, plot resolution options, function search and multi-function landscape comparison.
- Added direct handoff from a selected function to the Experiment Studio.
- Tightened the minimum classical benchmark dimension to D >= 2.
- Fixed the v0.3.0 frontend load-error branch that referenced an undefined state setter.

## 0.3.0 — Experiment Studio

- Added background experiment jobs with live, pollable execution state.
- Added NFE-level progress reporting and overall experiment-matrix progress.
- Added experiment job history for the current API process and persisted completed-job manifests.
- Added safe download endpoints for run, convergence, summary and configuration outputs.
- Added a functional React Experiment Studio with multi-select algorithms and benchmarks.
- Added protocol controls for dimension, independent runs, NFE budget, population size, seed and success tolerance.
- Added live execution monitor, result summary table and output downloads.

## 0.2.0 — Core Engine

- Added centralized objective evaluation and exact NFE budget enforcement.
- Added per-coordinate continuous problem bounds.
- Added PSO and Differential Evolution baseline implementations.
- Added algorithm factory registry.
- Added reproducible multi-algorithm benchmark experiment runner.
- Added run-level, convergence, summary CSV and configuration JSON exports.

## 0.1.0 — Initial scaffold

- Initial repository architecture, local web interface scaffold, core abstractions,
  five classical benchmarks, Random Search smoke-test algorithm and initial statistics helpers.
