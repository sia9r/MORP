<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-49FF114A917BD80E
-->

# MORP v0.6.0 — Experiment Analytics & PSO Component Ablation

This document defines the v0.6.0 analysis outputs and the scope of the implemented ablation workflow. The features are intended to make experimental evidence easier to inspect; they do not certify an optimizer or a benchmark suite.

## 1. Experiment Analytics

Analytics is generated on demand for a completed background experiment job:

```text
GET /api/v1/analytics/jobs/{job_id}
```

The endpoint reads the archived `runs.csv`, `convergence.csv` and `experiment_config.json`. It writes two additional artifacts into that experiment's result directory:

- `analytics.json`
- `analysis_report.md`

They can then be downloaded through the existing job-file endpoint.

### 1.1 Convergence aggregation

Each run's best-so-far trace is carried forward as a step function onto a common NFE grid with up to 41 points spanning 1 to the configured maximum NFE. The grid contains no duplicate integer NFE values. Curves are grouped by benchmark and algorithm/profile. At each grid point the analytics output includes:

- Mean best-so-far objective value
- Median best-so-far objective value
- 25th and 75th percentiles (interquartile band)

The UI plots the mean curve and shades the interquartile range. This band is a descriptive run-to-run spread summary, not a confidence interval.

### 1.2 Population diversity

PSO and DE record a population-spread value at the same checkpoints used for their convergence traces. Each decision coordinate is first scaled to [0, 1] using the problem bounds:

\[
\tilde{x}_{ij} = \frac{x_{ij}-l_j}{u_j-l_j}
\]

The reported value is:

\[
\Delta(P) =
\frac{1}{N\sqrt{D}}
\sum_{i=1}^{N}
\left\|\tilde{x}_i-\bar{\tilde{x}}\right\|_2
\]

where \(N\) is population size, \(D\) is dimension, and \(\bar{\tilde{x}}\) is the normalized population centroid. The metric is bounded between 0 and 0.5 for points within the box constraints.

This is a descriptive spread indicator. It is not a measure of fitness, convergence quality, or decision-space coverage. Random Search has no persistent population, so its diversity is explicitly not applicable rather than being reported as zero.

### 1.3 Descriptive ranks

For each benchmark, algorithms are ranked by their mean final fitness across the independent runs in that experiment. Lower objective values receive better (lower) ranks; ties receive average ranks.

The overall average rank is the arithmetic mean of each algorithm's per-benchmark ranks. It is descriptive only. Objective values from different benchmarks are not pooled because their scales and landscapes differ.

### 1.4 Paired Wilcoxon and Holm correction

For each benchmark, every pair of algorithms is compared using only seeds present for both algorithms. The signed difference is:

\[
d_i = f_A(s_i)-f_B(s_i)
\]

For minimization, a positive difference favours algorithm B. The Wilcoxon signed-rank helper also reports a paired rank-biserial effect size with the same direction: positive values indicate that A tends to have higher (worse) objective values than B.

Holm's step-down adjustment is applied to the family of pairwise Wilcoxon p-values within each benchmark. Comparisons without at least two common seeds are omitted.

### 1.5 Friedman omnibus test

For a benchmark with at least three algorithms, the Friedman test is applied to the seed blocks common to every algorithm in that benchmark. At least two common blocks are required by the current implementation.

Friedman tests are performed separately for each benchmark. The current workflow does not pool raw objective values across benchmarks, and it does not apply an additional correction across the separate benchmark-level Friedman tests.

### 1.6 Interpretation limits

- Seed matching is the runner's declared pairing policy. Researchers remain responsible for deciding whether this is appropriate for their experimental question.
- A shared seed is not a substitute for documenting the randomization and experimental design.
- A small p-value is not a measure of practical importance.
- Average ranks are descriptive and do not replace paired inferential tests.
- A missing diversity curve is expected for algorithms without a persistent population.
- Analytics summarizes the stored runs; it does not independently validate the algorithm implementation or benchmark reference values.

## 2. PSO Component Ablation

The Ablation Studio currently supports the implemented canonical global-best PSO only.

A study consists of four variants:

| Variant | Component change |
|---|---|
| PSO — Baseline | All terms retain their configured values |
| PSO — No inertia | `inertia_start = 0`, `inertia_end = 0`; removes the velocity-memory contribution |
| PSO — No cognitive term | `cognitive = 0`; removes attraction toward the particle's personal best |
| PSO — No social term | `social = 0`; removes attraction toward the swarm's global best |

The study uses:
- The same selected benchmarks for all variants
- The same dimension and objective-evaluation budget
- The same base population size and other non-ablated PSO parameters
- The same seed sequence for every variant and benchmark
- At least two independent runs, so paired tests can be computed when common seeds are present
- An NFE budget larger than the effective population size, ensuring at least one PSO update step after initialization

A saved PSO parameter profile may be selected as the base configuration. Otherwise, the numerical settings entered in the Ablation Studio are used.

### 2.1 Design archive

Every ablation output includes `ablation_design.json`. It records the base configuration, source profile (if selected), variants, removed components, parameter overrides and controlled protocol.

The general experiment configuration and per-run CSV also preserve the effective optimizer parameters returned by the optimizer implementation.

### 2.2 What the ablation does and does not establish

Each variant disables one named term while keeping the remaining base parameters fixed. The resulting differences estimate the contribution of that term under the tested PSO implementation, benchmark set, seed schedule and evaluation budget.

This is not a proof of universal causality. It does not show that the same component has the same effect for other PSO variants, other algorithms, other objective landscapes or other parameter settings. The current implementation does not provide generic ablation support for DE or arbitrary user-added optimizers.

## 3. API additions

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/experiments/ablation` | Start a four-variant PSO component-ablation job |
| `GET` | `/api/v1/analytics/jobs/{job_id}` | Analyze a completed job and create JSON/Markdown artifacts |
| `POST` | `/api/v1/statistics/holm` | Apply Holm adjustment to a supplied p-value family |

The frontend exposes these capabilities through the **Ablation** and **Analytics** workspaces.

## 4. Output files

Standard experiment files remain available:

- `runs.csv`
- `convergence.csv` (now includes `population_diversity`; blank for Random Search)
- `summary.csv`
- `experiment_config.json`

Ablation studies additionally include:

- `ablation_design.json`

After analytics has been requested, the archive additionally includes:

- `analytics.json`
- `analysis_report.md`

## 5. Reproducibility and versioning

MORP v0.6.0 preserves the original raw run-level records. The analytics artifacts are derived from those files and can be regenerated. The analysis report should be interpreted together with `experiment_config.json`, `ablation_design.json` (for ablation studies), and the raw CSV files.
