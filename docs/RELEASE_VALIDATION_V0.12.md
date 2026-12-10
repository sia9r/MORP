<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0120
-->

# MORP v0.12.0 — Final Validation & Publication Readiness

## Source baseline

- Input: `MORP_v0.11.0_Advanced_Experimental_Research.zip`
- Input ZIP CRC: passed before development.
- Previous release baseline: 144 Python tests passed.
- Release metadata: Python package, API, web package, project config and citation updated to `0.12.0`.

## Implemented scope

- Added a reproducible release audit CLI and `morp-audit` entry point.
- Added declared-optimum checks for all built-in classical benchmarks.
- Added an 8 × 17 optimizer/benchmark implementation-contract matrix.
- Added fixed-seed repeatability checks on three representative benchmarks.
- Added machine-readable JSON, Markdown and provenance-manifest audit outputs.
- Added deterministic release ZIP packaging and SHA-256 sidecar generation.
- Added release archive checks for version consistency, ZIP integrity, duplicate/path-traversal members, symlinks, secret-like filenames and private-key markers.
- Added regression tests for the audit matrix, numerical invariants, repeatability, archive safety and reproducible packaging.
- Expanded CI to cover Python 3.10–3.13 on Linux, Windows and macOS, plus the existing three-platform web production build.
- Added a dedicated CI release job to run the audit and package/upload the release artifacts only after the validation, web-build and dependency-security jobs succeed.
- Added Python `pip-audit --strict` and npm `npm audit --audit-level=high` as CI release gates.

## Executed local checks

| Check | Result |
|---|---:|
| Full Python test suite | 332 passed |
| Release audit (17 optima + 136 optimizer cases + 24 repeatability cases) | 177 passed, 0 failed |
| Python `compileall` (`src`, `tests`, `scripts`) | passed |
| Ruff | not installed in the local environment; configured in CI |
| TypeScript strict check with temporary minimal dependency declarations | passed |
| Vite production build | not available in the offline packaging environment |
| CSS parse with `tinycss2` | 561 top-level nodes, 0 parse errors |
| SPDX / REUSE coverage | 120 files passed |
| Reproducible package hash comparison | passed in two consecutive local builds |
| ZIP CRC and release archive validation | passed; 123 files |

## Additional local environment notes

- Local environment: Python 3.13.5 on Linux.
- Editable package installation with `--no-deps` and the installed `morp-audit --help` entry point passed.
- GitHub Actions workflow YAML parsed successfully with the four expected jobs (`python`, `web`, `security`, `release`).
- TSX syntax diagnostics: 0 errors; temporary-stub TypeScript check passed. These checks do not replace the real dependency-backed Vite build.
- The npm dependency installation attempt was interrupted by the execution environment's 60-second network limit; no lockfile was generated or committed.
- Two consecutive package builds produced identical SHA-256 digests; the final digest is published alongside the release archive.
- `pip check` reports an environment-wide pre-existing `moviepy`/`Pillow` version conflict (`moviepy` requires Pillow below 12; the environment has Pillow 12.3.0). `moviepy` is not a MORP declared dependency.

## External checks not performed locally

- GitHub Actions on Windows, Linux and macOS.
- Python 3.10, 3.11, 3.12 and 3.13 matrix execution.
- Dependency-backed Vite build and browser UI/accessibility checks.
- Live dependency vulnerability database review (`pip-audit` and `npm audit` are configured as CI gates but were not run locally).
- Third-party CEC provider certification and independent external benchmark validation.
- Publisher identity authentication for the generated checksum; a checksum is not a digital signature.

## Scientific limitations

- The release audit verifies declared optimum metadata against the implemented objective and checks algorithm result contracts. It does not prove global optimality.
- The optimizer matrix uses a finite smoke budget; it is not a performance ranking.
- Repeatability checks cover selected fixed-seed cases, not statistical robustness.
- No new claim of universal algorithm superiority or scientific certification is made by this release.
