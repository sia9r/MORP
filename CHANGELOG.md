# Changelog

## 1.1.0 — Algorithm Studio & Research Development

- Expanded the built-in optimizer registry from 8 to 16 methods with first-party implementations of Firefly Algorithm (FA), Bat Algorithm (BA), Sine Cosine Algorithm (SCA), Harmony Search (HS), Cuckoo Search (CS), Moth-Flame Optimizer (MFO), Salp Swarm Algorithm (SSA), and Ant Lion Optimizer (ALO).
- Added documented parameter schemas, update equations, pseudocode and literature references for the eight new methods.
- Added a reusable operator library for initialization, selection, mutation and boundary repair.
- Added Algorithm Studio UI for Python source editing/import, project creation, version snapshots, component metadata, code generation, project ZIP export and VS Code URI handoff.
- Added conservative MATLAB-to-Python subset conversion with unsupported-line diagnostics.
- Added static Python AST/optimizer-contract inspection; user code is not executed by the local API.
- Added opt-in AI source review through an environment-configured OpenAI-compatible endpoint.
- Added paired MATLAB/Python output comparison with absolute and relative tolerances; results are explicitly scoped to supplied test vectors.
- Expanded English and Persian README documentation, API notes, algorithm catalog and converter limitations.
- Updated release identity to 1.1.0.

## 1.0.0 — Unified Research Optimization Platform

- Consolidated the previous 0.21–0.26 roadmap and introduced a unified multiobjective optimization API surface and Pareto-quality indicators.
- Preserved the workflow library, plugin manager, engineering optimization, experiment orchestration, statistics, provenance and ProofMark reporting.

See `docs/` for the detailed historical release notes and validation reports.
