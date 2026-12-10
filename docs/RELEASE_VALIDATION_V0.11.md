<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-VALIDATION-0110
-->

# MORP v0.11.0 — Release Validation

## Source baseline

- Input: `MORP_v0.10.0_Engineering_Optimization_Lab.zip`
- Source archive: ZIP CRC passed before development.
- Previous release test baseline: 127 Python tests passed.
- Package, API, web package, project metadata and citation versions updated to 0.11.0.

## Implemented scope

- Parameter sensitivity study with common seed sequences.
- Deterministic bounded candidate search for automatic parameter tuning.
- Full two-factor interaction grids and a descriptive 2×2 difference-in-differences contrast.
- General algorithm-configuration ablation with automatic baseline and paired seed alignment.
- Seed-based robustness summaries and dispersion diagnostics.
- Percentile-bootstrap confidence intervals for means and paired mean differences.
- Paired Cohen's dz and Hedges' gz, plus Wilcoxon rank-biserial effects.
- Confidence intervals and standardized paired effects in archived Analytics.
- Bounded thread parallelism in standard batch experiments, PSO ablation jobs and Research Lab studies.
- Aggregate run/NFE guards for standard batches and aggregate NFE/dimension-work guards for Research Lab.
- Atomic task checkpoints and configuration-verified resume for Research Lab studies.
- Aggregate study workload guards for task count, total NFE and dimension-weighted evaluation volume.
- Research API endpoints, Research Lab GUI, documentation and provenance manifests.

## Executed checks

| Check | Result |
|---|---:|
| Full Python test suite | 144 passed |
| Research study designs (5 types) | covered by unit tests |
| Checkpoint interruption and resume | covered by unit tests |
| Configuration-drift rejection | covered by unit tests |
| Sequential vs parallel seeded objective equality | covered by unit tests |
| Bootstrap CI and paired effect-size helpers | covered by unit tests |
| Archived Analytics CI/effect-size integration | covered by integration tests |
| Research API archive and provenance | covered by API tests |
| Python `compileall` over `src/` | passed |
| TypeScript strict check with temporary minimal React/lucide declarations | passed |
| TSX syntax diagnostics | 0 errors |
| CSS parse with tinycss2 | 0 parse errors across 561 top-level nodes |
| SPDX / REUSE coverage | 113 files passed |
| Launcher `--help` smoke test | passed |
| ZIP integrity and SHA-256 | passed after packaging |

## Not verified here

- Full Vite production build: package dependencies are not installed in the packaging environment. A strict TypeScript check with temporary React/lucide declarations and a TSX syntax pass do not replace the dependency-backed production build.
- Browser-based UI, keyboard navigation and responsive testing.
- GitHub Actions on Windows, macOS and Linux.
- Ruff lint and full supported-Python version matrix.
- Distributed/process-based scheduling, cooperative cancellation and concurrent multi-process checkpoint locking.
- Empirical calibration of statistical power for different run counts.
- Hyperparameter tuning beyond finite numeric candidate grids; no Bayesian or continuous-domain tuner is included.

## Scientific cautions

- A finite candidate search may overfit its benchmark and seed set. Confirm selected settings on fresh seeds and additional problems.
- Parameter sensitivity and interaction effects are conditional on the declared design.
- Generic ablation contrasts do not establish causal mechanisms.
- Seed robustness does not measure noisy-objective or distribution-shift robustness.
- Bootstrap intervals with small samples can be unstable.
- Thread parallelism may not accelerate CPU-bound Python code on every platform.
- MORP's statistical output supports transparent reporting; it does not certify scientific validity or algorithmic superiority.
