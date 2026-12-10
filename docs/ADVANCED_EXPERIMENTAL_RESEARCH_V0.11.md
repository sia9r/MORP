<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-ADVANCED-RESEARCH-0110
-->

# MORP v0.11.0 — Advanced Experimental Research

## Scope

The v0.11.0 Research Lab adds a reproducible study engine for numeric constructor parameters of registered single-objective optimization algorithms. It complements, rather than replaces, the standard experiment runner, archived Analytics pipeline and PSO-specific component-ablation job.

The five supported study designs are:

1. **Sensitivity** — one algorithm parameter is varied over a declared list while all other settings, benchmark, evaluation budget and seed sequence are held fixed.
2. **Automatic tuning** — a declared numeric parameter grid is enumerated when it fits the trial budget; otherwise a deterministic seeded sample of unique grid combinations is evaluated. The lowest mean final fitness is selected.
3. **Parameter interaction** — a full two-factor Cartesian design is evaluated. For a complete 2×2 design, the engine reports a difference-in-differences contrast on the objective scale.
4. **General ablation** — user-defined algorithm-parameter configurations are compared on common seeds. A baseline is inserted automatically if one is not supplied.
5. **Robustness** — one fixed configuration is repeated over an explicit seed list or a generated consecutive seed sequence; run-to-run spread and quantiles are reported.

The engine currently studies algorithm constructor parameters. It does not tune benchmark definitions, engineering design variables, constraint equations or source code.

## Experimental controls

Each configuration receives the same seed sequence. Each task is identified by its variant and seed. The algorithm is instantiated independently for each task and receives the selected seed and exact NFE budget.

The study request records:

- algorithm and benchmark identifiers;
- dimension, population size and NFE budget;
- base seed or explicit robustness seed list;
- number of runs per configuration;
- worker count;
- confidence level and success tolerance;
- study-specific parameter values or variant definitions.

The current engine limits a study to 1,200 algorithm executions, 16 workers, 200 runs per configuration, 200 tuning candidates and 100 values per factor. Aggregate budgets are also capped at 50 million objective evaluations and one billion dimension-coordinate evaluation units. These are execution guardrails, not statistical power recommendations.

## Parameter sensitivity

A sensitivity study requires `parameter` and at least two unique numeric `values`. For each value, MORP executes the same seed sequence. The output includes best, worst, mean, median, sample standard deviation, success rate, mean runtime, mean NFE and a percentile-bootstrap confidence interval for the mean.

When there are at least three parameter levels and both the parameter values and mean fitness vary, Spearman's rank correlation is reported as a descriptive monotonic association. It is not a causal sensitivity derivative and it does not describe untested regions.

Example specification:

```json
{
  "study_type": "sensitivity",
  "algorithm": "PSO",
  "benchmark": "Sphere",
  "parameter": "social",
  "values": [0.5, 1.0, 2.0, 3.0]
}
```

## Automatic parameter tuning

The tuning study accepts a `parameter_space` object whose keys are constructor parameter names and whose values are lists of finite numeric candidates. If the full Cartesian grid contains no more than `trials` combinations, every combination is evaluated. Otherwise, a deterministic seeded sample of unique combinations is selected. This is a finite candidate search, not Bayesian optimization, evolutionary hyperparameter optimization or continuous-domain optimization.

The best candidate is the one with the lowest mean final fitness over the configured common seed set. The result retains both the tuned factor values and the complete effective constructor configuration, including the request's population size. Because the same runs are used for candidate selection and scoring, the selected candidate can be optimistically biased. Confirm it on fresh seeds and, ideally, on additional benchmarks before treating it as a final configuration.

Example:

```json
{
  "study_type": "tuning",
  "algorithm": "PSO",
  "benchmark": "Sphere",
  "parameter_space": {
    "inertia_start": [0.7, 0.9, 1.1],
    "inertia_end": [0.2, 0.4],
    "cognitive": [1.0, 2.0],
    "social": [1.0, 2.0]
  },
  "trials": 12
}
```

Constructor validation remains authoritative. Invalid combinations (for example, an inertia end value larger than its start value) fail rather than being silently repaired.

## Parameter interactions

An interaction study accepts two distinct constructor parameters and a list of at least two values for each. The complete Cartesian product is evaluated using common seeds.

For a 2×2 design with factor levels \(A_0,A_1\) and \(B_0,B_1\), MORP reports:

\[
I = (\bar{y}_{A_1B_1}-\bar{y}_{A_1B_0})
  -(\bar{y}_{A_0B_1}-\bar{y}_{A_0B_0})
\]

This contrast is a descriptive interaction on the benchmark's objective scale. It is not an ANOVA decomposition, a universal parameter interaction coefficient or a causal claim. Designs with more than two levels are returned as a full grid without a single interaction contrast.

## General configuration ablation

The generic ablation study accepts a list of named variants with parameter overrides. If a `baseline` variant is absent, a baseline using the request's population size and algorithm defaults is added. Every variant is evaluated on the same seeds.

For each non-baseline variant, MORP aligns observations by seed and reports:

- paired mean difference (baseline minus variant);
- percentile-bootstrap confidence interval for that difference;
- paired Cohen's \(d_z\) and small-sample corrected Hedges' \(g_z\);
- Wilcoxon signed-rank p-value and rank-biserial effect size.

For minimization, a positive baseline-minus-variant difference means the variant achieved a lower (better) objective on average. Effect-size direction and confidence intervals must be interpreted with the paired design and objective scale in mind. This is controlled configuration comparison, not automatic causal identification.

## Robustness and stability

The robustness study repeats a fixed parameter configuration across at least two unique seeds. It reports mean and median, sample standard deviation, percentile-bootstrap confidence interval, 10th and 90th percentiles, success rate and coefficient of variation where the absolute mean is nonzero.

This measures seed-to-seed dispersion for one fixed benchmark, dimension, configuration and NFE budget. It does not measure robustness to noise, model misspecification, benchmark shifts, hardware changes or adversarial perturbations.

## Confidence intervals and effect sizes

`statistics/inference.py` provides:

- percentile bootstrap confidence intervals for a sample mean;
- paired bootstrap confidence intervals for the mean paired difference;
- paired Cohen's \(d_z\);
- small-sample corrected Hedges' \(g_z\);
- independent-sample Cohen's \(d\) and Hedges' \(g\) helpers.

The archived experiment Analytics pipeline now includes mean confidence intervals and paired standardized effect sizes alongside Wilcoxon, Friedman, Holm adjustment and rank-biserial effects. Bootstrap intervals use a deterministic resampling seed derived from the experiment seed and group identity. For a constant non-zero paired difference, the standardized paired effect is undefined and is returned as `null` rather than infinity.

Bootstrap intervals are percentile intervals, not exact guarantees. With few runs, interval estimates are unstable; report the number of independent runs and the full descriptive distribution. Statistical significance does not imply practical importance.

## Parallel execution

The batch experiment runner and Research Lab support 1–16 thread workers. Tasks use independent algorithm instances and explicit seeds. Result records are written in deterministic task order even though completion order can vary.

Thread-based execution is intended for bounded local parallelism and may not speed up every CPU-bound Python workload because of interpreter and hardware constraints. The standard batch runner also caps planned work at 10,000 runs and 100 million aggregate NFE; Research Lab applies its own task, NFE and dimension-weighted work caps. Runtime comparisons should be performed under a controlled system load. MORP does not provide a distributed scheduler, process isolation, cancellation or a cluster queue in this release.

## Checkpoint and resume

Each Research Lab study writes:

- `study_config.json` — the original normalized study configuration;
- `checkpoint.json` — task identity, configuration hash, completed observations and status;
- `research_result.json` — aggregated result after all tasks complete;
- `provenance.json` — SHA-256/Merkle manifest for the completed study directory.

After each completed task, the checkpoint is updated through an atomic temporary-file replacement. A resume request verifies the configuration hash and skips task indices already recorded in the checkpoint. A changed configuration is rejected; start a new study instead. The resume API is:

- `POST /api/v1/research/studies`
- `GET /api/v1/research/studies/{study_id}`
- `POST /api/v1/research/studies/{study_id}/resume`

The initial POST runs synchronously. If a client or server process stops while the request is in progress, use the study ID supplied by the caller or recovered from the `results/research/` directory to inspect and resume the checkpoint. Checkpoints are local files, not a transactional multi-process job database. Do not run two resume requests for the same study concurrently.

## API request fields

Common fields:

- `study_type`: `sensitivity`, `tuning`, `interaction`, `ablation` or `robustness`;
- `algorithm`, `benchmark`, `dimension`, `max_evals`, `population_size`;
- `runs`, `seed`, `workers`, `confidence`, `success_tolerance`.

Study-specific fields:

- sensitivity: `parameter`, `values`;
- tuning: `parameter_space`, `trials`;
- interaction: `parameter_a`, `values_a`, `parameter_b`, `values_b`;
- ablation: `variants` (`id`, optional `label`, `parameters`);
- robustness: optional `parameters` and explicit `seeds`.

All parameter names must exist in the selected algorithm constructor and values must be finite numeric scalars. Algorithm constructors perform their normal domain validation.

## Scientific limitations

- The tuning winner is selected on the same benchmark and seed set used for scoring; use fresh confirmation runs.
- Sensitivity is conditional on the tested levels, selected benchmark and fixed remaining settings.
- A 2×2 interaction contrast is descriptive and is not a general factorial ANOVA.
- Ablation effects are paired configuration contrasts; they do not prove universal component causality.
- Robustness is seed-based only, not noise or distribution-shift robustness.
- Bootstrap intervals with small run counts should be interpreted cautiously.
- Parallel runtime is hardware/load dependent; NFE is the more stable budget for algorithmic comparison.
- A finite candidate search does not certify a globally optimal hyperparameter configuration.
