<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0130
-->

# MORP v0.13.0 — Release Validation

## Local checks executed

| Check | Result | Notes |
|---|---:|---|
| Full Python test suite | **340 passed** | Includes engineering, API, provider-mock and CEC audit tests |
| Built-in release audit | **177 passed, 0 failed** | 17 optimum checks, 136 optimizer/benchmark checks, 24 repeatability checks |
| Python compileall | Passed | `src`, `tests` and `scripts` |
| SPDX / REUSE coverage | Passed | 123 files covered by comment headers or `.reuse/dep5` |
| CSS parse | Passed | 561 top-level nodes, 0 parse errors |
| CI workflow YAML parse | Passed | Five jobs: Python, web, CEC, security and release |
| Engineering catalog metadata | Passed | Release `0.13.0`, eight executable built-in problems |
| Editable MORP install | Passed | `pip install --no-deps --no-build-isolation -e .` |
| `morp-audit --help` | Passed | Console entry point installed and callable |
| `morp-cec-audit --help` | Passed | Console entry point installed and callable |
| CEC provider missing-path behavior | Passed | Without the optional provider, audit writes a diagnostic report and exits with status 2 |
| Release ZIP | Passed | 126 files; ZIP CRC verified; two consecutive builds produced identical SHA-256; sidecar matched archive digest |

## CEC provider validation boundary

The local environment did not have `opfunu-core` installed. An attempt to download `opfunu-core==2026.0` was blocked by the execution environment's DNS/network restriction. Therefore:

- Live instantiation of the 11 CEC year families was **not run locally**.
- Adapter behavior is covered by mocked provider tests, including function-ID parsing, multiple `x_global` candidates, reference-value matching, skip diagnostics and the CEC audit protocol.
- CI now has a dedicated job that installs the optional `cec` extra and runs `morp-cec-audit` at dimension 10, retaining the JSON/Markdown report as an artifact. Its result is pending the external CI run.
- A provider integration audit is not independent certification of official CEC data files, transformations, competition tracks or global optima.

## Checks not run locally

- Ruff lint: Ruff is not installed in this environment; the CI Python job runs `ruff check src tests scripts`.
- Frontend production build: `apps/web/node_modules` is absent, so the build was not run locally. The web CI job runs `npm install`, `npm audit --audit-level=high` and `npm run build` on Linux, Windows and macOS.
- Live dependency vulnerability audit: CI runs `pip-audit --strict` against the optional CEC dependency set and `npm audit --audit-level=high`; neither online vulnerability database check was run locally.
- External Python/OS matrix and GitHub Actions release artifact publication remain pending.

## Engineering catalog boundary

The eight built-in engineering models all pass finite-objective and constraint-contract tests. Additional checks cover published-scale Pressure Vessel and Welded Beam points, exhaustive discrete-domain enumeration for Gear Train Design, and a feasible active-constraint candidate for the exact Tubular Column constants in this release. These checks do not certify every model against every literature variant, and the catalog is not exhaustive across engineering disciplines.

## Release interpretation

The local Python core and release audit passed. The optional live CEC provider, dependency vulnerability databases, frontend production build and external CI matrices remain pending. Do not describe v0.13.0 as containing every CEC competition track or every engineering problem, and do not claim independent scientific certification beyond the checks explicitly listed above.
