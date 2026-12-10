<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-D5EB66D6D3ED2DD5
-->

# MORP v0.17.0 — Universal Experiment Builder

## Purpose

v0.17.0 connects the v0.15 dynamic registry/metadata foundation and the v0.16 multi-suite/CEC explorer to a preflight-validated experiment matrix. The matrix dimensions are:

- selected registered algorithms (including saved algorithm profiles and discovered algorithm plugins);
- selected executable benchmark/function names from the benchmark registry;
- one or more requested problem dimensions;
- independent repeated runs using a controlled seed sequence.

This increment extends the current continuous single-objective experiment runner. It does not claim that every problem type or CEC Track is executable by that runner.

## Experiment planning API

`POST /api/v1/experiments/plan` accepts the same request model as the existing experiment execution endpoints. The legacy `dimension` field remains supported. The optional `dimensions` list enables multi-dimension designs.

Example request:

```json
{
  "algorithms": ["PSO", "DE", "GWO"],
  "benchmarks": ["Sphere", "Rastrigin"],
  "dimension": 30,
  "dimensions": [10, 30, 50],
  "runs": 30,
  "max_evals": 15000,
  "population_size": 30,
  "seed": 2026,
  "algorithm_parameters": {
    "PSO": {
      "population_size": 30,
      "inertia_start": 0.9,
      "inertia_end": 0.4,
      "cognitive": 2.0,
      "social": 2.0
    },
    "DE": {
      "population_size": 30,
      "differential_weight": 0.5,
      "crossover_rate": 0.9
    }
  }
}
```

The `dimension` field is retained for compatibility with older clients and for clients that do not send `dimensions`. When `dimensions` is supplied, it is the active dimension set. Values must be unique integers from 2 through 10,000; at most 20 dimensions may be selected.

The plan response includes:

- `is_valid` and the selected dimensions;
- one matrix cell for every algorithm × benchmark/function × dimension combination;
- per-cell `ready` or `incompatible` status and human-readable reasons;
- selected algorithm, benchmark, dimension and run counts;
- total planned runs and aggregate NFE budget;
- safety limits and an execution-scope note.

The planner performs registry discovery and contract checks only. It does not instantiate optimizers, evaluate objective functions, benchmark runtime, or certify convergence quality.

## Compatibility rules

The current standard batch runner accepts `ContinuousProblem` and scalar minimization. A matrix cell is marked incompatible when:

- the selected benchmark is not present in the registry for the requested dimension;
- the algorithm implementation is not registered;
- the algorithm does not declare the current single-objective/continuous/`ContinuousProblem` execution contract;
- its effective population size violates the implementation's minimum population requirement;
- the design exceeds the configured total-run or aggregate-NFE safety limit.

The plan does not silently adapt discrete variables, constrained engineering formulations, or multiobjective problems to the continuous runner. Engineering models remain on their dedicated engineering solver path. CEC Tracks that require multiobjective or discrete execution remain outside this runner until a compatible execution contract is implemented.

## Parameter configuration

`algorithm_parameters` maps each selected algorithm ID to its own parameter dictionary. Built-in numeric parameters are validated with the canonical built-in parameter catalog, including type, range and implementation-specific cross-field constraints. Third-party plugin parameters are validated against the plugin's registered JSON-safe schema; supported schema types include integer, number, boolean, string and select.

A selected saved profile supplies its stored base algorithm and parameter values. Per-experiment overrides are merged and validated for that experiment only; the saved profile itself is not modified. Numeric built-in profile persistence remains unchanged. Non-numeric plugin parameter values are accepted for per-experiment configuration but are not stored through the existing numeric-only profile store.

No Python source, import path, expression, or executable code is accepted through this API.

## Multi-dimension execution and records

The existing batch runner now creates tasks over:

`algorithm × benchmark × dimension × run`

The same base seed sequence is reused across algorithms for each benchmark and dimension. Each row in `runs.csv` and `convergence.csv` records `dimension`. `summary.csv` groups by algorithm, benchmark and dimension rather than combining different problem sizes.

The background job response includes the selected `dimensions` and `current_dimension`, and progress events carry the dimension associated with the active run. The existing job status, result files, provenance manifest and download endpoints are retained.

## Dimension-aware analytics

Archived analytics derives the dimensions from run-level observations. When a job contains multiple dimensions, benchmark labels are qualified (for example, `Sphere (D=10)` and `Sphere (D=30)`) before grouping. Descriptive summaries, ranks, paired tests and convergence curves are therefore computed within a single benchmark/dimension condition. Single-dimension legacy archives retain their original benchmark labels.

## GUI changes

Experiment Studio now provides:

- a comma-separated dimension set with duplicate/range/count validation;
- schema-driven per-algorithm controls for numeric, boolean, string and select parameters;
- a server-validated Matrix Preview showing total cells, runs, aggregate NFE and incompatible cells;
- a launch flow that re-runs preflight before starting a background job;
- live display of the active dimension.

The Benchmark & CEC Explorer remains the source of selected executable function names. The catalog browsing dimension remains separate from the experiment dimension set; the server checks that every selected function exists at every requested experiment dimension.

## Safety limits

- Maximum dimensions per experiment: 20.
- Maximum planned runs: 10,000.
- Maximum aggregate objective evaluations: 100,000,000.
- Existing worker limit: 1–16.
- Existing API bounds for individual dimensions, runs and max evaluations remain in force.

The server rejects plans that exceed these limits before starting work.

## Scientific limitations

A compatible matrix cell only means the selected registered implementation and problem satisfy the current runner contract. It does not imply that an optimizer is suitable for a problem, that a benchmark implementation is independently certified, that a run will converge, or that one algorithm is superior. Comparisons still require an explicit experimental protocol, sufficient independent runs, suitable statistics and careful interpretation.

CEC provider code/data remain external. The optional provider was not installed in the v0.17 build environment, so live CEC function execution is not claimed by this release.

## Audit artifacts

The release's classical optimizer/benchmark contract audit and engineering catalog audit are included as machine-readable JSON, Markdown reports and provenance manifests beneath `docs/audits/v0.17/`. Each manifest records project version 0.17.0 and hashes the associated report artifacts.
