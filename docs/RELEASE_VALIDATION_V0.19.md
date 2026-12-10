<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-V019-0001
-->

# MORP v0.19.0 — Release Validation

## Scope

This release adds the local reusable experiment workflow library. The optimization algorithms, benchmark formulas, experiment planner semantics and job execution engine are not changed. Preset create/update requests are validated through the existing `ExperimentRequest`, algorithm/parameter validation and experiment planner.

## Validation results

| Check | Result | Notes |
|---|---:|---|
| Python test suite | **395 / 395 passed** | Includes all v0.18 tests plus eight v0.19 workflow-store, API and UI-contract tests. |
| Classical release audit | **177 / 177 passed** | D=5, NFE=64, seed=2026, population=6; output and unsigned provenance manifest under `docs/audits/v0.19/classical/`. |
| Engineering catalog audit | **40 / 40 passed** | 13 built-in engineering models and 9 reference designs; output and unsigned provenance manifest under `docs/audits/v0.19/engineering/`. |
| Workflow store/API tests | **Passed** | CRUD, persistence, duplicate names, invalid IDs, bounded tags, finite JSON and rejection of invalid algorithm selections. |
| TypeScript/TSX syntax parse | **Passed** | Global TypeScript `transpileModule` parsed `App.tsx`, `main.tsx` and `WorkspaceChrome.tsx` without syntax diagnostics. This is syntax-only. |
| CSS syntax parse | **Passed** | `tinycss2` parsed 749 top-level stylesheet nodes with zero parse errors. |
| Full TypeScript type-check | **Not verified** | React and lucide type packages were unavailable because npm dependency installation timed out. The attempted `tsc -b` therefore reports missing modules/JSX types; it is not counted as a passing type-check. |
| Vite production build | **Not verified** | `npm install --ignore-scripts --no-audit --no-fund --prefer-offline` timed out after 90 seconds; production build could not be run. |
| SPDX/provenance coverage | **Passed** | 162 project files covered by explicit comment headers and `.reuse/dep5` fallback. Both v0.19 audit manifests verify as unsigned integrity manifests. |
| ZIP CRC and release identity | **Passed** | Deterministic packager produced a 164-file v0.19.0 archive; archive paths, duplicate names, secret-like files, required files and CRC were validated. |
| Changed-file package / patch verification | **Passed** | 11 added, 18 modified, 0 deleted. `git apply --check` and patch application passed on the exact v0.18.0 release source; all 164 resulting packageable files matched v0.19.0 byte-for-byte. Changed-files ZIP CRC also passed. |

## Scientific interpretation

This increment is a workflow-management feature. The classical and engineering audits are regression checks only. They do not establish new algorithmic superiority, benchmark completeness, or independent validation of engineering models.

## Deployment note

The API is designed for MORP's local-workspace deployment. The workflow preset file is local project data. The API does not provide user authentication or multi-tenant isolation; do not expose it to untrusted networks without additional security controls.
