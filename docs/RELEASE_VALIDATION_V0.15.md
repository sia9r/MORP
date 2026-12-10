<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0150
-->

# MORP v0.15.0 — Release Validation

## Implemented scope

- Added shared namespaced tag taxonomy and metadata utilities for algorithms, continuous benchmarks and engineering problems.
- Extended algorithm registry records with capability descriptors, safe parameter schemas, tags and source metadata.
- Enabled algorithm plugins to declare tags, capabilities and JSON-safe parameter schemas through `morp_metadata`.
- Added stable benchmark IDs, suite IDs, tag sources, CEC year/function identifiers and optional provider-declared track metadata.
- Made CEC landscape and separability classification conservative when provider attributes are missing.
- Added selective CEC-year discovery and registry/tag discovery API endpoints.
- Added shared tags and capability metadata to engineering problem records and regenerated the engineering catalog snapshot.
- Removed obsolete `start.bat` and `start.sh` files; `python -m metaheuristic_lab` / `morp` remain the supported launcher paths.

## Local checks executed

| Check | Result | Notes |
|---|---:|---|
| Full Python test suite | **366 passed, 0 failed** | Includes metadata schema, plugin declaration, tag filters, selected CEC-year discovery, API compatibility and existing regression tests |
| Classical release audit | **177 passed, 0 failed** | 17 optimum checks, 136 optimizer/benchmark contract checks and 24 deterministic repeatability checks |
| Engineering catalog audit | **40 passed, 0 failed** | 13 engineering problems and 9 reference designs |
| Python compileall | Passed | `src`, `tests` and `scripts` |
| Editable package install | Passed | `pip install --no-deps --no-build-isolation -e .` produced and installed MORP 0.15.0 |
| CLI entry points | Passed | `morp`, `morp-audit` and `morp-engineering-audit` help commands executed |
| SPDX / REUSE coverage | Passed | 128 files covered; `.reuse/dep5` project-wide fallback restored in the source snapshot |
| API discovery smoke tests | Passed | `/api/v1/metadata/tags`, `/api/v1/registry/overview`, algorithm/benchmark/engineering filters and selected CEC-year discovery |
| Plugin metadata contract | Passed | Plugin tags, declared capabilities and JSON-safe parameter schema are registered and exposed |
| Release packaging tests | Passed | Reproducible archive, SHA-256 sidecar, path safety, secret detection and required-file checks |
| Release ZIP | Passed | 131 files; required-file/version checks and CRC passed; two consecutive builds produced identical SHA-256 |

## Environment-dependent checks not performed

- Live CEC provider audit: the optional OPFUNU-core provider is not installed in this environment. CEC integration tests use a deterministic fake provider; live provider data/coverage is not claimed.
- Frontend production build: `apps/web/node_modules` is absent and no package lockfile is included in the supplied repository snapshot. The React source was not changed in v0.15.0; only its package version marker was updated.
- Ruff: Ruff is not installed in this local environment. The CI configuration should run `ruff check src tests scripts` when available.
- External Python/OS CI matrix, live dependency vulnerability database checks and browser accessibility checks require the repository's external CI environment.

## Scientific and architectural boundaries

- Unimodal/multimodal landscape tags are distinct from single-/multi-objective tags.
- Benchmark landscape and separability tags are added only when supported by benchmark or provider metadata. Missing provider attributes are not interpreted as evidence of hybrid/composition or non-separable structure.
- Provider-declared CEC tracks are exposed only when the installed provider supplies track metadata. MORP does not infer missing tracks.
- Plugin-declared capabilities are surfaced as declarations and are not independently certified.
- The current optimizer execution contract remains single-objective continuous `ContinuousProblem`. Engineering problems retain their separate constrained-design API/solver.
- The new registry overview and metadata endpoints are backend foundations. The current web GUI has not yet been converted to consume dynamic tag filters; that is planned for later increments.
- The existing batch runner still accepts the existing algorithm × benchmark × run matrix. A generalized multi-suite, multi-year, per-dimension experiment-plan schema is not part of v0.15.0.

## Release interpretation

The local Python core, metadata discovery API, 365 tests, 177 classical audit checks and 40 engineering audit checks passed. Live CEC-provider execution, frontend production build and external CI/security checks remain pending their required environments.
