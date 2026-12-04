<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-8AB3905A7970346C
-->

# MORP v0.3.0 — Validation Record

## Checks completed

- Python test suite: **20 passed**.
- Python source compilation (`compileall`): **passed**.
- TypeScript/JSX syntax transpilation for `apps/web/src/App.tsx`: **passed**.
- Background job integration: verified job creation, NFE-level progress events, completion state, persisted manifest reload, and CSV download endpoint.
- Output path guard: verified that non-allowlisted file paths cannot be downloaded.
- Experiment API validation: verified unknown and duplicate selections are rejected before a job is queued.

## Checks not completed in this environment

- Full frontend dependency installation and `npm run build` were not completed because `npm install` timed out while resolving packages. The project still pins frontend package versions in `apps/web/package.json`; run `npm install` and `npm run build` locally to perform the full frontend build.
- Ruff linting was not run because Ruff is not installed in the validation environment.
- The Python tests ran in the available Python 3.13 environment. The project declares Python 3.10+; run the test suite in the target Python 3.10.11 environment as part of local verification.

## Scientific limitations

This release does not certify the scientific validity of PSO or DE against external reference implementations. It does not add validated CEC suites or executable engineering problems. Random Search remains a software-pipeline smoke-test baseline. Statistical tests are not automatically applied to the experiment summaries.
