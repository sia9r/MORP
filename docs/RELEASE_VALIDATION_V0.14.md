<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0140
-->

# MORP v0.14.0 — Release Validation

## Implemented scope

- Increased the built-in engineering registry from eight to thirteen executable models.
- Added I-Beam Design, Multi-Disc Clutch Brake, Piston Lever Design, smooth three-unit ELD and non-convex valve-point ELD.
- Added multiobjective I-Beam (deflection/area) and Multi-Disc Clutch Brake (mass/stopping time) views for the existing NSGA-II engine.
- Added the `morp-engineering-audit` command and JSON/Markdown/Provenance artifacts.
- Added nine feasible or best-known reference-design checks.
- Updated the engineering catalog JSON, API test coverage, bilingual READMEs, architecture notes and CI release job.

## Local checks executed

| Check | Result | Notes |
|---|---:|---|
| Full Python test suite | **355 passed** | Includes all previous tests plus v0.14 engineering, API, audit and packaging regression tests |
| Engineering catalog audit | **40 passed, 0 failed** | 13 built-in models; 9 reference designs; midpoint evaluation and deterministic repeat checks |
| Classical release audit | **177 passed, 0 failed** | 17 optimum checks, 136 optimizer/benchmark checks and 24 fixed-seed repeatability checks |
| Engineering audit CLI | Passed | Editable install and `morp-engineering-audit` console entry point executed successfully |
| Engineering audit provenance | Passed | JSON/Markdown report manifest verified by regression test |
| Python compileall | Passed | `src`, `tests` and `scripts` |
| SPDX / REUSE coverage | Passed | 127 files covered by comment headers or `.reuse/dep5` fallback |
| Engineering API catalog | Passed | API reports release `0.14.0` and 13 built-in models |
| CI workflow YAML | Passed | Five jobs: Python, web, CEC, security and release |
| CSS parse | Passed | 561 top-level nodes, 0 parse errors |
| Python package editable install | Passed | `pip install --no-deps --no-build-isolation -e .` |
| Ruff | Not run locally | Ruff is not installed; CI runs `ruff check src tests scripts` |
| Frontend production build | Not run locally | `node_modules` is absent; CI runs Vite build on Linux, Windows and macOS |
| Release ZIP | Passed | 130 files; required-file/version checks and ZIP CRC passed; two consecutive builds produced identical SHA-256 |

## Model-specific regression checks

- **I-Beam:** published feasible design satisfies the area and combined-stress residuals; two objective values are exposed.
- **Multi-Disc Clutch Brake:** reference point \((70,90,1,1000,2)\) is feasible and reproduces the mass scale \(0.2352424579\); stopping time is re-evaluated in consistent N·m units.
- **Piston Lever:** rounded reference point is feasible, including the active \(D/2-B\leq0\) geometry constraint.
- **Smooth ELD:** KKT equal-incremental-cost dispatch satisfies the 850 MW demand and reproduces the stated quadratic fuel-cost value.
- **Valve-point ELD:** non-convex objective is finite at the reference feasible dispatch; MORP does not declare a global optimum.
- **Existing catalog:** prior Pressure Vessel, Welded Beam, Gear Train, Tubular Column and remaining engineering model tests remain in the full test suite.

## External and environment-dependent checks not performed locally

- GitHub Actions Python matrix across Python 3.10–3.13 and Linux, Windows and macOS.
- Dependency-backed Vite production build and browser accessibility checks.
- Live `pip-audit` and `npm audit` vulnerability database checks.
- Live OPFUNU-core CEC provider audit; v0.14 does not change the provider's third-party status or the v0.13 validation boundary.
- Independent external review of every engineering formulation and every source-literature variant.

Ruff is not installed in the local environment; the CI Python job continues to run `ruff check src tests scripts`.

## Scientific boundaries

- The I-Beam and Multi-Disc Clutch Brake additional objectives are explicit MORP multiobjective extensions. They are not represented as the canonical objective set in every source formulation.
- The ELD model is a smooth three-unit 850 MW no-transmission-loss case. The valve-point case is non-convex and has no declared global optimum.
- No AC/DC Optimal Power Flow case importer or solver is included.
- No complete TEMA heat-exchanger rating model, chemical process synthesis suite or finite-element structural optimizer is included.
- A passing catalog audit verifies executable contracts and declared regression points; it does not prove global optimality, code compliance, equipment safety or applicability to a real plant.

## Release interpretation

The local Python core, engineering catalog audit and all 355 tests passed. The release archive is built and checked separately after the source and documentation are frozen. External CI, dependency-security databases and the dependency-backed frontend build remain pending their GitHub Actions run.
