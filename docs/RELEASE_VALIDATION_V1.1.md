# MORP v1.1.0 — Release Validation

## Scope

This report records checks run in the current build environment. A passing Python suite does not substitute for a production frontend build, browser E2E testing, or installation tests on every supported operating system.

## Automated checks

| Check | Result | Evidence |
|---|---:|---|
| Python unit/API/integration suite | **448 passed** | `python -m pytest -q` with `PYTHONPATH=src` |
| Classical benchmark optimum checks | **17 / 17 passed** | `docs/audits/v1.1/classical/release_audit.json` |
| Algorithm × benchmark contract matrix | **272 / 272 passed** | 16 algorithms × 17 classical functions, D=5, NFE=64 |
| Fixed-seed repeatability | **48 / 48 passed** | 3 selected benchmark cases per registered algorithm in release audit |
| Total release audit checks | **337 / 337 passed** | `docs/audits/v1.1/classical/release_audit.json` |
| Python wheel build | **passed** | `morp-1.1.0-py3-none-any.whl` built with `pip wheel --no-deps --no-build-isolation` |
| Algorithm Studio project/version tests | **passed** | `tests/test_algorithm_studio_v11.py` |
| MATLAB subset conversion syntax tests | **passed** | `tests/test_algorithm_studio_v11.py` |
| Component operator bounds/determinism contracts | **passed** | `tests/test_algorithm_studio_v11.py` |

## Frontend validation limitation

A production Vite build was **not run** in this environment. The frontend `node_modules` directory was absent, and the npm registry was not reachable from the build environment. Running the globally installed TypeScript compiler therefore reported missing `react`, `react-dom`, `lucide-react`, and JSX type declarations. Those errors are consistent with missing dependencies and do not establish that the frontend build passes or fails after `npm install`.

On a network-connected developer machine, run:

```powershell
cd apps/web
npm install
npm run build
```

The release should not be marked frontend-verified until `npm run build` succeeds.

## Scope and known limitations

- Eight additional optimizers are first-party implementations based on published update mechanisms; the implementation variant and parameters must be cited in research reports.
- Algorithm Studio stores and versions user source and statically inspects it. It does not execute arbitrary imported Python inside the API or automatically register custom projects in the experiment engine.
- The operator composer generates an editable starter optimizer using initialization, selection, mutation and boundary repair. Other selected component categories are saved as design metadata; they are not all automatically compiled into executable code.
- MATLAB conversion covers a limited syntax subset. It does not translate arbitrary MATLAB programs or guarantee semantic equivalence.
- Numerical equivalence is checked only for paired user-supplied output vectors. Passing those vectors is not a universal proof.
- AI review is optional and requires a user-configured compatible endpoint. Source is sent only after the user explicitly requests analysis.
- CEC provider coverage remains optional and provider-dependent; this release does not claim all CEC tracks are included.
- Windows/macOS/Linux launcher aliases and stop scripts are included. Cross-platform end-to-end installation tests were not run in this environment.

## Release decision

The Python research backend and package build pass the checks listed above. The frontend production build and platform-specific launcher acceptance tests remain pending. Treat v1.1.0 as a development release until those checks pass on the target systems.
