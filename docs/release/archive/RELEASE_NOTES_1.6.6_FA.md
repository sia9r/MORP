# MORP 1.6.6 — CEC 2021/2022 dimension handling and PySOA protocol preset

## CEC 2021 and CEC 2022
- Selecting CEC 2021 or CEC 2022 while the current explorer dimension is not supported automatically switches both the explorer and Experiment Protocol to D=10.
- The bundled OPFUNU-core provider was directly exercised at D=10: CEC 2021 F1-F10 (10 functions) and CEC 2022 F1-F12 (12 functions) loaded successfully.
- These two suites are supported at D=10 and D=20. They are additional benchmark suites, not part of the PySOA article's reported benchmark set.

## PySOA article budget preset
- Added a one-click Experiment Protocol preset: 30 independent runs, population size 30, and 15,000 NFE per run.
- Dimensions remain user-selected because the article uses different dimensions by benchmark section.
- Random seed 2026 is retained as MORP's reproducibility seed; the article does not report this seed.

## Article reproduction facts checked against PySOA.pdf
- Classical benchmarks: 30 independent runs, population 30, 500 iterations, 15,000 NFE per run.
- CEC 2019: 10 functions, 30 independent runs, 500 iterations, population 30, implying 15,000 NFE per run.
- CEC 2017: 29 functions, dimensions 10/30/50/100, 30 independent runs, population 30, 500 iterations, 15,000 NFE per run.
- CEC 2021/2022 are not part of the PySOA article's reported benchmark suite; treat them as supplementary experiments.

## Important protocol discrepancy
- PySOA Table 3 reports all CEC 2019 functions at D=10 and [-100,100].
- The official CEC 2019 100-Digit Challenge technical report prescribes D=9/16/18 for F1/F2/F3 and D=10 for F4-F10, with different bounds for F1-F3.
- MORP's official CEC 2019 loader follows the technical report. To reproduce the article's reported numbers exactly, an explicitly separate article-reported implementation/protocol is needed; do not silently substitute the official suite.

## Validation
- Bundled provider test at D=10: 1 targeted test passed; it asserts 10 CEC 2021 and 12 CEC 2022 functions.
- TypeScript TSX syntax transpile: 0 diagnostics.
- Full Python test suite did not complete within the available validation window; do not treat it as fully passed.
- Full Vite production build not run.
