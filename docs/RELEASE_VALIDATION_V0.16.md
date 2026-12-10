<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0160
-->

# MORP v0.16.0 — Release Validation

## Implemented scope

- Extended benchmark suite status to discover actual `morp.benchmarks` plugin suites, counts, providers and declared license notes.
- Added multi-suite, Function ID, Track, landscape and separability filters to benchmark discovery.
- Extended CEC catalog discovery with Function ID, Track, tag and text filters, per-year counts and discovered Function IDs.
- Added `include_cec=false` for callers that need built-in/plugin benchmarks without triggering optional CEC discovery.
- Upgraded the web Function Explorer to a multi-suite Benchmark & CEC Explorer with suite selection, CEC year loading, declared Track filters, metadata Tag filters, Function ID search and individual add/remove selection for Experiment Studio.
- Preserved the existing experiment-job request and execution contracts.
- Excluded TypeScript incremental compiler caches from deterministic release archives.

## Local checks executed

| Check | Result | Notes |
|---|---:|---|
| Full Python test suite | **371 passed** | Includes v0.16 API and dynamic plugin-suite regression tests |
| Classical release audit | **177 passed, 0 failed** | 17 optimum checks, 136 optimizer/benchmark checks and 24 fixed-seed repeatability checks |
| Engineering catalog audit | **40 passed, 0 failed** | 13 built-in models and 9 reference designs |
| Multi-year CEC adapter tests | Passed | Uses controlled fake provider classes; not a live external provider run |
| CEC Function ID / Track / Tag filters | Passed | Tests verify only provider-declared metadata is used |
| Multi-suite API filters | Passed | Tests cover suite name/ID, Function ID, Track and classifications |
| Optional provider exclusion | Passed | `include_cec=false` returns the built-in/plugin catalog without CEC discovery |
| Dynamic plugin suite discovery | Passed | Suite count and declared provider license are read from plugin metadata |
| Python compileall | Passed | `src`, `tests` and `scripts` |
| SPDX / REUSE coverage | Passed | 130 files covered by comment headers or `.reuse/dep5` fallback |
| API smoke checks | Passed | Health, benchmark catalog, suite catalog, selected-year CEC diagnostics and metadata tags |
| Frontend TSX syntax parse | Passed | TypeScript parser reported zero syntax diagnostics for `App.tsx` |
| CSS parse | Passed | 585 top-level CSS nodes; zero parse errors |
| Editable package install and CLI help | Passed | Installed `morp==0.16.0`; `morp`, `morp-cec-audit` and `morp-engineering-audit` help commands executed |
| Ruff | Not run locally | Ruff is not installed in the available environment |
| Frontend production build | Not run locally | `npm install` did not complete in the available environment; no `node_modules` were available |
| Live CEC provider audit | Not run locally | Optional OPFUNU-compatible provider is not installed; provider behavior is covered with controlled fake-provider tests |
| External CI matrix | Not run locally | Must be confirmed by the repository's GitHub Actions run |
| Deterministic release ZIP | Passed | 133 files; required-file/version checks and ZIP CRC passed; two consecutive builds produced identical SHA-256 |

## Scientific and implementation boundaries

- CEC year choices are limited to the years documented by the configured optional provider adapter. This does not imply full coverage of every CEC competition or Track.
- Track filters are only exposed when the installed provider supplies Track metadata. MORP does not infer Track labels.
- Landscape and separability tags are only applied when metadata declares them.
- The CEC execution adapter remains limited to compatible continuous single-objective `ContinuousProblem` functions.
- Multi-suite selection loads functions into the existing Experiment Studio. A new persisted universal experiment-plan format is deferred to v0.17.0.
- Provider code and data remain external; the adapter's integration checks are not independent technical-report certification.
- A successful Python test suite does not substitute for the unavailable frontend build, live CEC audit or external CI matrix.
