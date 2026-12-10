<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-92CB0847671B4167
-->

# Architecture
The scientific core is independent of the GUI. Algorithms implement a common interface. Benchmark problems expose objective, bounds, dimension, and reference metadata. Engineering problems return objective and explicit constraint diagnostics. Experiments preserve raw runs and provenance. The API and GUI are clients of the core.

Current implementation (v0.10.0): eight built-in optimizers, 17 built-in classical functions, entry-point discovery for algorithms/benchmarks/engineering models, an optional external OPFUNU adapter for selected CEC years, background experiment jobs, non-parametric statistics, analytics, provenance manifests, ProofMark reports and six executable constrained engineering formulations. CEC provider code/data are external and have not been independently certified by MORP. Engineering formulations have limited regression coverage; only two reference-scale points are currently tested.


## Experiment job lifecycle (v0.3.0)

The local API can submit a batch experiment as a background job. The API process owns a
thread-backed `ExperimentJobManager`; it creates a unique output directory, tracks the
current algorithm/function/run/seed and NFE progress, and exposes the state through
polling endpoints. The batch runner emits run-started, optimizer-progress and run-completed
events. The completed run archive is written to CSV/JSON, with a final `job_status.json`
manifest. Active state is in memory; completed and failed manifests are loaded on API restart.
This is a local single-process execution model, not a distributed queue or parallel scheduler.


## v0.8.0 Research Report Studio

The reporting package converts completed, provenance-verified experiment folders into PDF
reports and detached proof packages. Report packages are stored separately under
`results_reports/<job_id>/` so report generation does not mutate the source experiment folder.
The web API exposes report listing, generation, verification and allow-listed file downloads.


## v0.9.0 Algorithm and benchmark extension points

Built-in algorithms are registered through `AlgorithmRegistry`. Third-party algorithm packages
can contribute entry points under `morp.algorithms`; each plugin must return an
`OptimizationAlgorithm` and should use the centralized `ObjectiveEvaluator` to respect the
NFE budget. The registry records plugin-load diagnostics and keeps the built-in catalog
available if an optional plugin fails.

Built-in and third-party benchmark problems are assembled by `get_benchmark_registry`.
Benchmark plugin packages contribute entry points under `morp.benchmarks` and return
`dict[str, ContinuousProblem]` for the requested dimension. The optional OPFUNU adapter is
loaded only when OPFUNU is separately installed. It maps provider objects and metadata to
MORP's `ContinuousProblem` interface; the third-party dependency is not bundled.

The Function Explorer uses a two-coordinate slice. It varies x1 and x2 and fixes the
remaining coordinates at a declared reference vector when one is available. The plot is
not a full-dimensional visualization. For a provider that does not supply a valid
reference vector, the adapter marks the missing reference and uses the bounds midpoint
only for the visualization slice; that fallback is not described as the global optimum.

API discovery endpoints:

- `/api/v1/algorithms`
- `/api/v1/benchmarks?dimension=D`
- `/api/v1/benchmarks/suites?dimension=D`
- `/api/v1/plugins`

The local API still runs in one process. Entry-point discovery does not make experiment
execution distributed or parallel; that remains a separate future architecture change.


## v0.10.0 Engineering Optimization Lab

The `engineering` package is separate from the classical `ContinuousProblem` benchmark registry. An `EngineeringProblem` declares named `DesignVariable` objects, `ConstraintSpec` objects, objective equations and raw constraint functions. Variable repair supports real, integer, binary and stepped-discrete values. Constraint evaluation retains raw residuals and derives normalized violations using each constraint's declared sense, tolerance and scale.

The single-objective adapter maps a design vector to the existing optimizer contract and minimizes a scaled penalty surrogate. It re-evaluates the final design with the original engineering equations before reporting feasibility. Penalty fitness is not reported as the engineering objective.

`multiobjective.py` provides NSGA-II with non-dominated sorting, crowding distance, simulated binary crossover, polynomial mutation and feasibility-first constraint domination. The welded-beam model supplies fabrication cost and tip deflection as a built-in two-objective trade-off.

Custom models are persisted separately in `configs/custom_engineering_problems.json`. Their objective and constraint expressions are parsed through a restricted AST expression language; imports, attributes, comprehensions, statements and arbitrary function calls are rejected.

Engineering search artifacts are written beneath `results/engineering/` with an `engineering_result.json` and a directory provenance manifest. This is a local archive with tamper-evident hashes, not a publisher signature.
