<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-890AED548D8D944A
-->

# Changelog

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
