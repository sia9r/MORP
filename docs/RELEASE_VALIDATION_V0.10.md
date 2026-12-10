<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0100
-->

# MORP v0.10.0 — Release Validation

## Source baseline

- Input: `MORP_v0.9.0_Algorithm_Benchmark_Ecosystem.zip`
- Archive integrity: ZIP CRC check passed before extraction.
- Baseline Python suite: 100 tests passed with `PYTHONPATH=src`.
- Release version updated to 0.10.0 in Python package, API, `pyproject.toml`, web package, project metadata and citation metadata.

## Implemented engineering scope

- Six executable engineering models.
- 4 variable kinds: real, integer, binary and stepped-discrete.
- 3 constraint senses: less-than-or-equal, greater-than-or-equal and equality.
- Raw residual and normalized violation reporting.
- Static, adaptive and death-penalty constrained single-objective adapter.
- NSGA-II multiobjective engine with feasibility-first constraint domination.
- Safe AST-based custom objective and constraint expressions.
- Persistent custom problem definitions.
- Engineering API and GUI.
- Engineering result JSON archives and per-run provenance manifests.

## Executed checks

| Check | Result |
|---|---:|
| Full Python test suite | 127 passed |
| SPDX / REUSE coverage audit | 105 files passed |
| Engineering built-in model evaluation | 6 / 6 passed |
| Pressure-vessel reference-scale regression | passed |
| Welded-beam reference-scale regression | passed |
| Constraint normalization and discrete repair tests | passed |
| Single-objective solver integration | passed |
| NSGA-II integration | passed |
| Custom expression validation / unsafe syntax rejection | passed |
| Engineering API catalog / solve / NSGA-II / custom model | passed |
| Python import and compilation through pytest collection | passed |
| `compileall` over `src/` | passed |
| `python -m metaheuristic_lab --help` cross-platform launcher smoke test | passed |
| TypeScript strict check with temporary minimal React/lucide declarations | passed |
| TSX transpilation syntax diagnostics | 0 |
| CSS parse with tinycss2 | 0 parse errors |
| ZIP integrity after packaging | checked separately in release process |

Tests were run in the available Python 3.13 environment using `PYTHONPATH=src`. A fixed-seed PSO smoke run (1,200 NFE, population 40) returned feasible designs for all six built-in engineering models. A 1,200-NFE NSGA-II smoke run on Welded Beam returned a feasible 40-point final non-dominated set. These are execution smoke tests, not optimum certificates or comparative performance studies.

The project's declared minimum is Python 3.10; a full three-version (3.10/3.11/3.12) matrix was not executed in this environment.

## Not verified here

- Full Vite production build: not run because project dependencies are not installed in the packaging environment. npm dependency installation did not complete in the available time window. The TypeScript check used temporary minimal React/lucide declarations, and TSX transpilation checked syntax; neither substitutes for the full dependency-backed Vite build.
- Browser-based UI and responsive testing: not run.
- GitHub Actions on Windows, macOS and Linux: pending after repository upload.
- Ruff lint: not available in the environment.
- Live OPFUNU / CEC suite execution: optional external dependency; not used by the engineering module.
- Independent validation of all six engineering formulations against reference implementations and published optimum tables: not completed. Two common reference-scale points are covered by regression tests; remaining models need a separate validation pass before publication-grade claims.

## Scientific cautions

- A penalty-based heuristic can return an infeasible candidate. Always inspect raw residuals and normalized violations.
- Penalty scaling affects search behavior; record the chosen method and factor.
- NSGA-II returns the final population's non-dominated set, not a mathematically certified global Pareto front.
- The built-in three-bar truss and cantilever formulations use conventional benchmark scaling. They are not project-specific finite-element models.
- Custom expression models must be independently checked for units, physical validity, domain restrictions and reference solutions.
