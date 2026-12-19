# MORP 1.6.0 — Release validation

## Scope

- Chunked, resumable PySOA paper-reproduction runner for Classical 23, CEC 2017 (29 functions × four dimensions), and official CEC 2019 100-Digit Challenge (per-function dimensions).
- Provider integration audit CLI and one-click cross-platform research-run menu.
- Fixed-dimension metadata for official CEC 2019 functions.
- Friedman Kendall's W and degrees of freedom; Wilcoxon zero/nonzero pair counts, rank sums, and existing Holm correction.
- Statistical Lab display for Kendall's W and nonzero paired sample counts.
- Release and Update packaging without pytest/bytecode/build caches.

## Executed validation

| Check | Result | Notes |
|---|---|---|
| Python tests | **484 passed** | `PYTHONPATH=src:. pytest -q` |
| PySOA Classical smoke | **Passed** | 690 runs, 207,000 NFE, 23 Friedman tests, 2,415 paired Wilcoxon comparisons; 2 runs × 300 NFE, smoke only |
| Full reproduction plan | **Passed** | 149 benchmark cells, 52 chunks, 67,050 runs, 1,005,750,000 NFE at article-sized settings |
| CEC provider audit | **Blocked: provider missing** | 126 function instances expected; 0 loaded in this offline build environment |
| Frontend production build | **Not verified** | React/Vite dependencies were not present; npm offline installation failed because the package cache had no React type package |
| Full release package | **Passed** | 262 files; archive validator passed; caches excluded |
| Update overlay | **Passed** | Update ZIP overlaid on 1.1.0 baseline plus four explicit deletions exactly reconstructs Full 1.6.0 |
| Text patch | **Passed** | Patch applied and verified for text files; two binary research attachments are carried by Update ZIP |

## Scientific status

A passing smoke test validates pipeline execution only; it is not a paper-grade performance result. The full 30-run/15,000-NFE matrix has not been executed in this build environment.

CEC provider integration checks are not independent C/C++/MATLAB parity certification. The provider is a separate GPL-3.0-only package and is not bundled. The one-click MORP launcher explains the license and offers to install it into the private `.venv`; no manual pip command is required.

Comparator source-port parity remains pending for several algorithms; xSCMA-ES remains provisional. Current constructor defaults are snapshotted by the runner, but this is not a complete Table 4 transcription. Classical Appendix A inconsistencies (F6, F8, F13, F15 and fixed-dimensional bounds/optima, particularly F19) remain explicit and are not silently corrected.

PySOA Initial Population is unchanged.
