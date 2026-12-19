# MORP 1.6.1 — Release validation

## Verified in this build
- Applied cumulative Update files over the supplied MORP 1.1.0 archive.
- Applied the four explicit deletions.
- Confirmed the resulting tree is byte-for-byte identical to the Full 1.6.1 project tree (before runtime-generated cache/results).
- Full Python test suite: **486 passed**.
- Classical PySOA smoke: **690 runs**, **207,000 NFE**, **8 chunks**, **23 Friedman tests**, **2,415 paired Wilcoxon comparisons**; this is a pipeline smoke only (2 runs, 300 NFE), not the article-scale result.
- Plan-only command completed: **149 benchmark cells**, **52 chunks**, **67,050 runs**, **1,005,750,000 NFE**.
- Python-only cross-platform reproduction bootstrapper added; it does not require Node.js or launching the web UI.

## Not verified / must not be claimed
- `opfunu-core==2026.0` is not installed in this offline build environment.
- CEC preflight reports provider_missing: expected 126 function instances, loaded 0.
- Full 67,050-run / 1,005,750,000-NFE article matrix has not been executed.
- CEC adapter integration is not independent official C/C++/MATLAB parity certification.
- Several comparator algorithms still need source-code trace parity; xSCMA-ES remains provisional.
- Frontend production build was not executed in this environment.

## Protocol scale
- Classical: 23 functions, D=30.
- CEC 2017: 29 functions × D={10,30,50,100}.
- CEC 2019: 10 functions using per-function official 100-Digit Challenge dimensions.
- 15 registered algorithms (PySOA + 14 comparator entries as mapped by the runner).
- Population 30, 30 independent runs, 15,000 NFE per run.
