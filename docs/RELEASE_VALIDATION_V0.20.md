<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-V020-0001
-->

# MORP v0.20.0 — Release Validation

## Scope

This release adds a unified installed-plugin inventory and a local enable/disable policy for the existing algorithm, benchmark and engineering Python entry-point groups. It does not add package installation, package removal, arbitrary source upload or new optimizer/problem execution contracts. Built-in catalogs and existing experiment workflows are retained.

## Validation results

| Check | Result | Notes |
|---|---:|---|
| Python test suite | **408 / 408 passed** | Includes v0.19 regression tests and new metadata discovery, activation-policy, registry skip, API and UI-contract tests. |
| Classical release audit | **177 / 177 passed** | D=5, NFE=64, seed=2026, population=6; output and unsigned integrity manifest under `docs/audits/v0.20/classical/`. |
| Engineering catalog audit | **40 / 40 passed** | 13 built-in engineering models and 9 reference designs; output and unsigned integrity manifest under `docs/audits/v0.20/engineering/`. |
| Plugin manager tests | **Passed** | Metadata-only discovery (no `EntryPoint.load()`), persistent enable/disable policy, unknown plugin rejection and skip-before-import behavior for all three registry groups. |
| Python compilation | **Passed** | `compileall` completed for `src` and `tests`. |
| TypeScript/TSX syntax parse | **Passed** | Global TypeScript `transpileModule` parsed `App.tsx`, `main.tsx` and `WorkspaceChrome.tsx` without syntax diagnostics. This is syntax-only, not a full type-check. |
| CSS syntax parse | **Passed** | `tinycss2` parsed 792 top-level stylesheet nodes with zero parse errors. |
| Full TypeScript type-check | **Not verified** | React and lucide type dependencies were not installed in the environment. |
| Vite production build | **Not verified** | npm registry access failed with DNS `EAI_AGAIN` while resolving `@vitejs/plugin-react`; no successful dependency installation or Vite build is claimed. |
| Ruff | **Not run** | Ruff is not installed in the build environment. |
| SPDX/provenance coverage | **Passed** | 174 project files covered by explicit comment headers and `.reuse/dep5` fallback. Both v0.20 audit manifests verify as unsigned integrity manifests. |
| ZIP CRC and release identity | **Passed** | Deterministic packager produced a 177-file v0.20.0 archive; archive paths, duplicate names, secret-like files, required files, CRC and SHA-256 were validated. |
| Changed-file package / patch verification | **Passed** | 13 added, 24 modified, 0 deleted. Changed-files ZIP CRC and member content passed. `git apply --check` and patch application passed on a fresh v0.19.0 extraction; all 177 resulting files matched the v0.20.0 release tree byte-for-byte. |

## Plugin behavior and safety boundary

The plugin inventory reads installed entry-point and distribution metadata without importing the plugin target. Existing registries check the persisted local activation policy before calling `EntryPoint.load()`. Third-party plugins remain enabled by default for backward compatibility. Explicit disable decisions are stored in `results/plugin_policy.json`; changing a setting applies at the next registry discovery and does not interrupt already-running jobs.

The API does not install or remove Python distributions. An enabled plugin is still executable Python code; package review, provenance, dependency and license review remain the operator's responsibility. The API is intended for local-workspace deployment and does not provide user authentication or multi-tenant authorization.

## Environment-specific coverage

No third-party MORP entry-point distributions were installed in the build environment. Discovery metadata and activation/skip behavior were tested with controlled fake entry points, but integration against an independently installed third-party plugin package was not performed. The optional OPFUNU CEC provider was not installed; no live external CEC suite execution is claimed.

## Scientific interpretation

The classical and engineering audits are regression checks. They do not establish new algorithmic superiority, benchmark completeness, independent CEC certification, plugin safety or scientific validity of third-party claims.
