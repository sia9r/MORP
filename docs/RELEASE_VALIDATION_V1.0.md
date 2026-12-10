<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-V100-0001 -->

# MORP v1.0.0 — Release Validation

## Release scope

This release consolidates the previously proposed v0.21–v0.26 work into one integrated v1.0.0 release. It does not claim that every possible optimization family, CEC suite, or third-party solver is included. The delivered scope is documented in `UNIFIED_OPTIMIZATION_V1.0.md`.

## Automated validation

| Check | Result | Notes |
|---|---:|---|
| Python test suite | **426 passed** | `PYTHONPATH=src python -m pytest -q`; no skipped or failed tests in this run. |
| Classical release audit | **177/177 passed** | 17 benchmark optimum checks, 136 optimizer/benchmark contract checks, 24 deterministic repeat checks; seed 2026, D=5, 64 NFE, population 6. |
| Engineering catalog audit | **40/40 passed** | 13 built-in engineering models; includes midpoint determinism and declared reference probes. |
| NSGA-II mixed-variable tests | **passed** | Binary variables remain in {0,1}; zero mutation probability is accepted and respected; invalid distribution indices are rejected. |
| Pareto quality indicator tests | **passed** | Exact 1-D/2-D hypervolume, seeded 3-D Monte-Carlo reproducibility, reference-front metrics and invalid-input handling. |
| API tests | **passed** | Legacy engineering route retained; unified optimization route and metrics endpoint exercised. |
| Python bytecode compilation | **passed** | All source and test modules compile. |
| Release ZIP validation | **passed** | Deterministic packager validated the 187-file archive, CRC, safe paths, duplicate names, required files, secret-like names and version consistency. |
| Changed Files ZIP | **passed** | 30 overlay entries: 10 new, 20 modified, 0 deleted; CRC and duplicate-path checks passed. |
| Git patch application | **passed** | Applied to a fresh v0.20.0 extraction; all 187 packageable files matched the final source tree by SHA-256. |

## Environment-dependent checks

| Check | Status | Limitation |
|---|---|---|
| Ruff | Not run | Ruff executable is not installed in the build environment. |
| Python wheel build | Not run | `build` module is not installed. |
| Frontend production build | Not run | No `node_modules` or lockfile is included; installing dependencies requires package-registry access. Node.js and npm are present, but dependency installation was not attempted without a lockfile. |
| Browser end-to-end | Not run | Requires a running API, installed frontend dependencies and a browser automation environment. |
| External GitHub CI | Not run | Requires the repository's external CI runner. |
| Optional OPFUNU/CEC execution | Not run | Optional provider/data package is not installed. MORP does not bundle CEC competition datasets. |

## Scientific interpretation

The classical release audit validates declared optima and optimizer implementation contracts for a finite smoke protocol. The engineering audit validates deterministic evaluation and declared reference probes. Neither audit proves global optimality, validates every literature formulation variant, or establishes algorithmic superiority.

NSGA-II uses feasibility-first constraint domination. The returned nondominated set is the final population's approximation, not a certified true Pareto front. Hypervolume is exact for one and two objectives and estimated by seeded Monte-Carlo sampling for three or more objectives; the standard error and an approximate 95% interval are returned. GD, IGD, additive epsilon and coverage are only computed when a reference front is explicitly supplied. These values depend on objective scaling and the reference front's validity.

Third-party plugin code and optional benchmark providers remain outside MORP's independent certification scope. Integer and stepped-discrete variables are handled by bounded variation followed by variable-specific repair; this is not a specialized combinatorial search operator.

## Audit artifacts

- `audits/v1.0/classical/release_audit.json`
- `audits/v1.0/classical/release_audit.md`
- `audits/v1.0/classical/provenance.json`
- `audits/v1.0/engineering/engineering_audit.json`
- `audits/v1.0/engineering/engineering_audit.md`
- `audits/v1.0/engineering/provenance.json`

## Post-release maintenance update — one-click launcher

This maintenance update keeps the v1.0.0 release identity and corrects the missing frontend type dependencies and first-run startup workflow.

| Check | Result | Notes |
|---|---:|---|
| Updated Python test suite | **436 passed** | Includes CEC provider consent/install workflow, partial-coverage diagnostics, expanded localization contract and existing launcher/package tests. |
| Launcher shell syntax | **passed** | `bash -n start_morp.sh "Start MORP.command"`. |
| Release packaging | **passed** | Updated archive contains 191 files; ZIP CRC, required-file/version checks and SHA-256 generation passed. |
| Executable launchers in ZIP | **passed** | macOS `.command` and Linux `.sh` launchers retain mode `0755`. |
| Git patch application | **passed** | Patch checked and applied to a fresh extraction of the original v1.0.0 source archive. |
| Frontend production build | **not verified** | `npm install` could not resolve `registry.npmjs.org` (`EAI_AGAIN`) in the isolated build environment. The React type dependencies are declared; run `npm install` and `npm run build` on a network-enabled machine before publishing. |

The one-click launchers require system Python 3.10+ and Node.js 20+. They create `.venv`, install MORP's runtime dependencies and install frontend packages when the manifests change. They do not install Python or Node.js themselves. On first run, the launcher offers to install the pinned OPFUNU-core CEC provider after showing its GPL-3.0-only license and coverage scope; the user may decline and continue without provider-backed CEC functions. Signing remains optional.


## Follow-up — Persian scientific UI and default CEC setup

| Check | Result | Notes |
|---|---:|---|
| Python regression suite | **441 passed** | Includes partial CEC suite diagnostics, default provider setup prompt, Persian UI localization contract and launcher failure handling. |
| Shell launcher syntax | **passed** | `bash -n start_morp.sh "Start MORP.command"`. |
| Frontend production build | **not verified** | The environment has no installed `node_modules`; npm registry access is unavailable in this execution environment. Run `npm install` and `npm run build` on a network-enabled system. |
| Live OPFUNU-core installation | **not verified** | The provider is offered by the launcher and pinned to 2026.0, but live PyPI installation and the real CEC catalog audit require network access. |
| Full CEC certification | **not claimed** | MORP exposes compatible continuous scalar single-objective functions from the provider-documented years; skipped functions are reported as partial coverage. Multiobjective, constrained and discrete CEC tracks are outside this adapter. |
