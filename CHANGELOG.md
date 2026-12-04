# Changelog

## 0.3.0 — Experiment Studio

- Added background experiment jobs with live, pollable execution state.
- Added NFE-level progress reporting and overall experiment-matrix progress.
- Added experiment job history for the current API process and persisted completed-job manifests.
- Added safe download endpoints for run, convergence, summary and configuration outputs.
- Added a functional React Experiment Studio with multi-select algorithms and benchmarks.
- Added protocol controls for dimension, independent runs, NFE budget, population size, seed and success tolerance.
- Added live execution monitor, result summary table and output downloads.
- Expanded the local web interface with algorithm and benchmark catalog views.

## 0.2.0 — Core Engine

- Added centralized objective evaluation and exact NFE budget enforcement.
- Added per-coordinate continuous problem bounds.
- Added PSO and Differential Evolution baseline implementations.
- Added algorithm factory registry.
- Added reproducible multi-algorithm benchmark experiment runner.
- Added run-level, convergence, summary CSV and configuration JSON exports.
- Added API endpoints for algorithm discovery and experiment execution.

## 0.1.0 — Initial scaffold

- Initial repository architecture, local web interface scaffold, core abstractions,
  five classical benchmarks, Random Search smoke-test algorithm and initial statistics helpers.
