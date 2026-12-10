<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-V018-0001
-->

# MORP v0.18.0 — Release Validation

## Scope

This release focuses on the web workspace shell and interaction design. Backend research and execution contracts are unchanged from v0.17.0. The v0.17.0 test suite was rerun against the v0.18.0 source tree to check for regressions.

## Validation results

| Check | Result | Notes |
|---|---:|---|
| Python test suite | **387 / 387 passed** | Includes all v0.17 regression tests plus seven UI shell contract tests. |
| Classical release audit | **177 / 177 passed** | D=5, NFE=64, seed=2026, population=6; output and provenance manifest under `docs/audits/v0.18/classical/`. |
| Engineering catalog audit | **40 / 40 passed** | 13 engineering models and 9 reference designs; output and provenance manifest under `docs/audits/v0.18/engineering/`. |
| TypeScript/TSX syntax parse | **Passed** | Global TypeScript `transpileModule` parsed `App.tsx`, `main.tsx` and `WorkspaceChrome.tsx` without syntax diagnostics. This is syntax-only, not a full type-check or Vite build. |
| CSS syntax parse | **Passed** | `tinycss2` parsed the full stylesheet without parse errors. |
| TypeScript/Vite production build | **Not verified** | `npm install` timed out; React, Vite and lucide dependencies were not available. |
| SPDX/provenance coverage | **Passed** | 150 project files covered by explicit comment headers and `.reuse/dep5` fallback. Both v0.18 audit manifests verify. |
| ZIP CRC and release identity | **Passed** | Deterministic release packager verified v0.18.0 identity, 153 files, archive paths and CRC. |
| Changed-file package / patch verification | **Passed** | 10 added, 23 modified, 0 deleted; patch passed `git apply --check`, applied cleanly to v0.17.0, and all 153 resulting files matched the release source byte-for-byte. |

## Environment-dependent checks

External GitHub Actions are not considered complete until run on the hosted repository. Optional live CEC execution is not required by this UI-only increment and remains dependent on the external `opfunu-core` provider. `npm install --ignore-scripts --no-audit --no-fund` timed out in this environment, so the production Vite build and full frontend type-check are not verified. The globally available TypeScript compiler reports missing React/lucide type modules; its remaining inferred-type diagnostics are not treated as an application type-check result.

## Scientific interpretation

The release does not claim changes to optimizer quality, benchmark conformance, engineering-model validity or statistical correctness. The existing v0.17.0 classical and engineering audit protocols are rerun as regression checks only.
