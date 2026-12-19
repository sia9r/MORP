# MORP 1.6.7 — PySOA protocol clarity and reproducibility

## Changes
- Adds an explicit, machine-readable CEC 2019 plan profile combining official 100-Digit Challenge dimensions/bounds with the PySOA paper's computational budget.
- Records the CEC 2019 Table 3 discrepancy instead of silently forcing D=10 for F01-F03.
- Exposes `pysoa_cec2019_official_with_paper_budget()` from `metaheuristic_lab.research`.
- Adds validation and regression tests for the protocol profile.

## Important scientific label
This profile is **not an exact reproduction of the PySOA paper's CEC 2019 Table 3**. It uses official CEC 2019 function definitions and the paper's run/population/NFE budget. F01-F03 retain official dimensions 9/16/18 and official bounds.

## What did not change
- PySOA equations and uniform-random initialization.
- Official CEC 2019 objective definitions.
- The existing experiment runner's NFE-based stopping behavior.
- CEC 2017 provider coverage; F30 remains missing in the bundled OPFUNU-core provider.

## Validation
- New protocol tests: pending in release build.
- Existing targeted PySOA tests: 20 passed on the 1.6.6 source tree.
- Provider audit: all 10 CEC 2019 functions loaded and provider checks passed; CEC 2017 remains partial.
- Independent MATLAB/C reference parity and full application build are not claimed.
