# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-2ED527F98D00257F

# MORP v0.9.0 — Release Validation Record

This record distinguishes checks actually executed in the build environment from checks that still require GitHub Actions or a network-enabled frontend build.

## Executed successfully

| Check | Result | Scope |
|---|---:|---|
| Python source compilation | PASS | `compileall` for `src/` and `tests/` |
| Python automated tests | PASS | 100 tests |
| SPDX / REUSE coverage audit | PASS | 94 commentable files and DEP5 fallback |
| Built-in optimizer integration smoke | PASS | 8 algorithms × 17 classical functions = 136 runs |
| Exact NFE in integration smoke | PASS | Every run recorded exactly 35 evaluations |
| Finite-result smoke check | PASS | All 136 best-fitness values were finite |
| Local launcher CLI | PASS | `python -m metaheuristic_lab --help` |
| Provenance CLI | PASS | `python -m metaheuristic_lab.provenance_cli --help` |
| Report CLI | PASS | `python -m metaheuristic_lab.reporting.cli --help` |
| Frontend source check | PASS, limited | TypeScript syntax/type pass using temporary dependency declarations |

The integration smoke test is a wiring and budget check. It is not a comparative algorithm benchmark and does not establish that one optimizer is superior to another.

## Not executed / pending external validation

| Check | Status | Reason |
|---|---|---|
| Full React/Vite production build | NOT RUN | npm dependency installation timed out in the build environment; no successful `npm install`/`npm run build` was obtained. |
| Ruff lint | NOT RUN | Ruff was unavailable in the build environment. |
| Live OPFUNU CEC execution | NOT RUN | OPFUNU was not installed; the adapter was tested using a mocked provider interface. |
| Windows/macOS/Linux CI | PENDING | Workflow matrix is configured for Python 3.10, 3.11 and 3.12 with Node.js 20; remote Actions results were not available during this build. |

## CEC provider boundary

The OPFUNU adapter is optional and is not included in the MORP archive. The adapter reports only functions that it can instantiate for the requested dimension and checks a provider-supplied `x_global` against `f_global` when a compatible vector is available. This check is not independent certification of the provider's source code, data files or benchmark definitions.

OPFUNU 1.0.4 PyPI metadata declares Python `>=3.7,<3.12`; the overlap with MORP's supported Python range is Python 3.10 and 3.11. Python 3.12+ requires a different compatible provider or plugin.

## Release decision

The Python-side v0.9 feature set passed its automated and integration checks in this environment. Do not mark the frontend production build, live CEC provider or cross-platform CI as verified until those external checks complete.
