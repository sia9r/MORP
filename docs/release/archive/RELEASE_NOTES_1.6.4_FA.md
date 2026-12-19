# MORP 1.6.4 — Offline CEC Benchmark Bundle

## Core change
- Bundled the exact user-provided `opfunu_core-2026.0-py3-none-any.whl` source package and benchmark data under `vendor/`.
- MORP no longer prompts to download/install `opfunu-core` during launch; CEC functions are available offline from the project archive.
- Removed the optional `morp[cec]` extra so a standard install cannot trigger a second provider download.
- Preserved OPFUNU-core's GPL-3.0-only license and upstream citation in `THIRD_PARTY_NOTICES.md` and the vendored license directory.

## CEC loader corrections
- CEC classes are filtered by their actual module to avoid imported legacy CEC classes being miscounted as CEC 2020 functions.
- Disabled eager Numba compilation for provider instances; CEC catalog discovery does not JIT-compile every function at application startup.
- CEC 2008 F7 remains executable even when its provider optimum-vector candidate does not reproduce the scalar `f_global`; the metadata records that the vector failed validation.
- CEC 2019 official 100-Digit Challenge loads all 10 functions at fixed dimensions F1=9, F2=16, F3=18, F4-F10=10.
- CEC 2021 and CEC 2022 load all 10 and 12 functions respectively at D=10 or D=20.
- CEC 2010's complete 20-function set is available at D=100; smaller dimensions load only a subset.
- CEC 2017 remains explicitly partial: the uploaded OPFUNU-core wheel contains F1-F29 including withdrawn F2, but not official F30. MORP reports 28 official-suite functions (F1 and F3-F29) and the missing F30 rather than inventing it.

## Observed adapter counts
At D=30: CEC 2005=25, CEC 2008=7, CEC 2010=5, CEC 2013=28, CEC 2014=30, CEC 2015=15, CEC 2017=28/29 official functions (partial), CEC 2019=10 fixed-dimension functions, CEC 2020=10, CEC 2021=0 (requires D=10/20), CEC 2022=0 (requires D=10/20).
At D=100: CEC 2010=20.
At D=10: CEC 2021=10 and CEC 2022=12.

## Validation
- New regression tests cover offline provider discovery, CEC 2019 fixed dimensions, CEC 2008 F7, CEC 2010 D=100, CEC 2021/2022 coverage, and the CEC 2017 F30 gap.
- Validation: 10 bundled-provider regression tests, 13 PySOA/CEC tests, 8 API tests, and 33 planner/launcher/metadata tests passed in targeted runs (64 total). `compileall` passed. Live API checks returned 17 built-in benchmarks by default, 10 CEC-2019 functions, 12 CEC-2022 functions at D=10, and 0 CEC-2022 functions at D=30 as expected. The full legacy test suite did not complete within the available execution window; frontend production build was not run.
- The CEC 2017 F30 gap is not silently papered over; it requires a separately sourced and independently validated implementation before claiming 29/29.

