<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-6E9380803F2B6FD1
-->

# MORP v0.17.0 — Release Validation

## Scope

This report records checks executed against the v0.17.0 source tree derived from the supplied v0.16.0 release ZIP. The report distinguishes completed local checks from build steps that could not be completed in this environment.

## Automated tests

| Check | Result | Notes |
|---|---:|---|
| Python test suite | **380 / 380 passed** | Executed with `PYTHONPATH=src:. pytest -q` on Python 3.13. |
| Existing v0.16 regression suite | Passed | The original 371 tests passed after the version/API contract updates; new planner/multi-dimension tests, schema-typed plugin parameter validation, plugin capability/constructor compatibility checks and a background-job integration test were added. |
| New universal planner tests | Passed | Matrix expansion, incompatible benchmark reporting, multi-dimension API planning and duplicate-dimension validation. |
| Multi-dimension batch and analytics | Passed | Run rows, summaries and analytics remain separated by dimension. |
| Background multi-dimension job | Passed | Job total runs, selected dimensions, current dimension and archived CSV output were checked. |
| Python compilation | Passed | `python -m compileall -q src tests scripts`. |

## Research audits

| Audit | Result | Scope |
|---|---:|---|
| Classical release audit | **177 / 177 passed** | 17 declared optimum checks, 8 × 17 optimizer/benchmark contract checks and 24 fixed-seed determinism checks; D=5, NFE=64, seed=2026, population=6. |
| Engineering catalog audit | **40 / 40 passed** | 13 engineering models and 9 reference designs. |
| Audit provenance manifests | **Passed** | Both classical and engineering audit manifests identify project version 0.17.0 and verify their report files. |
| CEC live audit | Not run | Optional `opfunu-core` provider is not installed in the build environment. The CEC provider remains external and optional. |

Passing the classical and engineering audits verifies the stated implementation contracts under the recorded finite protocols. It is not evidence of global convergence, algorithm superiority, complete CEC technical-report conformance, or engineering-code certification.

## Release identity and packaging

The following release identity fields were updated to `0.17.0` and are checked by the release packager:

- `pyproject.toml`
- `src/metaheuristic_lab/__init__.py`
- `src/metaheuristic_lab/api.py`
- `apps/web/package.json`
- `configs/project.json`
- `CITATION.cff`
- engineering catalog release metadata

The deterministic release packager was updated to require the v0.17.0 technical, validation and machine-readable audit reports. The classical and engineering audit JSON/Markdown outputs and their provenance manifests are included under `docs/audits/v0.17/`. Final ZIP integrity, SHA-256, changed-file manifest and patch-application checks are performed as part of the release packaging workflow.

## Environment-dependent checks not completed

| Check | Status | Reason |
|---|---|---|
| Full Vite production build | Not verified | `npm install` did not complete before the environment command timeout; no local `node_modules` tree was available. |
| Full frontend TypeScript project check | Not verified | Required frontend packages/type declarations could not be installed. |
| Ruff | Not run | Ruff is not installed in the environment. |
| External GitHub Actions matrix | Not run | Requires the repository's hosted CI environment. |
| Live CEC provider execution | Not run | Optional `opfunu-core` distribution is not installed. |

These items are not reported as passing. The release is locally validated for Python tests, classical/engineering audits and deterministic source packaging; frontend production build, optional-provider execution and external CI remain external verification items.
