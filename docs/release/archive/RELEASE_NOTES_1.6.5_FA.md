# MORP 1.6.6 — CEC dimension synchronization & PySOA reproduction protocol

## CEC 2021/2022 catalog fix
- The Experiment Protocol `Dimensions (comma-separated)` control now synchronizes the first valid dimension to the Benchmark & CEC Explorer catalog dimension.
- This fixes the confusing state where Experiment Protocol showed D=10 but the CEC Explorer continued requesting D=30 and reported zero compatible CEC 2021/2022 functions.
- Bundled provider smoke tests confirm CEC 2021 loads F1–F10 and CEC 2022 loads F1–F12 at D=10 and D=20.
- When multiple dimensions are entered, the first valid dimension controls catalog discovery; the experiment planner retains the full dimension list.

## PySOA paper reproduction
The supplied article reproduction notes specify Population=30, 30 independent runs, and NFE=15,000 per run (equivalent to 500 generations at population 30). Current values Population=30, Runs=10, NFE=5,000 are a reduced pilot budget, not a paper-matched protocol.
- Classical functions: mostly D=30; fixed-dimension functions retain their documented dimensions.
- CEC 2019 in the article: D=10 and [-100,100] for all ten functions (paper-reported protocol; this differs from official 100-Digit Challenge dimensions for F1–F3).
- CEC 2017 main article table: D=10; D=30/50/100 are referenced in supplementary materials.
- CEC 2021/2022 are not part of the PySOA article benchmark set; use them as separate extension experiments.
- Base seed 2026 is a reproducibility choice in MORP, not a seed value confirmed by the article.

## Validation
- Targeted bundled CEC provider and API tests: 13 passed.
- TypeScript TSX syntax/transpile check: 0 diagnostics.
- CEC provider actual loader: CEC 2021 10/10 and CEC 2022 12/12 at D=10 and D=20.
- Full frontend production build and complete legacy test suite were not run in this environment.
