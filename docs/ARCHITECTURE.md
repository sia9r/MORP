<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-92CB0847671B4167
-->

# Architecture
The scientific core is independent of the GUI. Algorithms implement a common interface. Benchmark problems expose objective, bounds, dimension, and reference metadata. Engineering problems return objective and explicit constraint diagnostics. Experiments preserve raw runs and provenance. The API and GUI are clients of the core.

Current implementation (v1.1.0): sixteen built-in optimizers (including first-party FA, BA, SCA, HS, CS, MFO, SSA and ALO implementations), Algorithm Studio project/version storage and operator composition, conservative MATLAB subset conversion and paired-output equivalence checks, 17 built-in classical functions, optional OPFUNU-core integration for 11 documented CEC competition years, a multi-suite Benchmark & CEC Explorer with Function ID/Track/tag filters and dynamic plugin-suite discovery, a seeded CEC provider integration audit, entry-point discovery for algorithms/benchmarks/engineering models, background experiment jobs, bounded threaded batch execution, a checkpointed Research Lab, bootstrap confidence intervals and paired effect sizes, a release audit covering the 16 × 17 optimizer/benchmark contract matrix, deterministic ZIP packaging, provenance manifests, ProofMark reports, thirteen executable engineering formulations and a dedicated engineering-catalog audit. CEC provider code/data remain external and are not independently certified by MORP. The engineering catalog is not exhaustive across disciplines.


## Experiment job lifecycle (v0.3.0)

The local API can submit a batch experiment as a background job. The API process owns a
thread-backed `ExperimentJobManager`; it creates a unique output directory, tracks the
current algorithm/function/run/seed and NFE progress, and exposes the state through
polling endpoints. The batch runner emits run-started, optimizer-progress and run-completed
events. The completed run archive is written to CSV/JSON, with a final `job_status.json`
manifest. Active state is in memory; completed and failed manifests are loaded on API restart.
This remains a local single-process job manager; the batch runner can dispatch independent run tasks to a bounded local thread pool, but this is not a distributed queue or cluster scheduler.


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
- `/api/v1/metadata/tags`
- `/api/v1/registry/overview`
- `/api/v1/cec/catalog`

The local API still runs in one process. Entry-point discovery does not make experiment
execution distributed or parallel; that remains a separate future architecture change.


## v0.10.0 Engineering Optimization Lab

The `engineering` package is separate from the classical `ContinuousProblem` benchmark registry. An `EngineeringProblem` declares named `DesignVariable` objects, `ConstraintSpec` objects, objective equations and raw constraint functions. Variable repair supports real, integer, binary and stepped-discrete values. Constraint evaluation retains raw residuals and derives normalized violations using each constraint's declared sense, tolerance and scale.

The single-objective adapter maps a design vector to the existing optimizer contract and minimizes a scaled penalty surrogate. It re-evaluates the final design with the original engineering equations before reporting feasibility. Penalty fitness is not reported as the engineering objective.

`multiobjective.py` provides NSGA-II with non-dominated sorting, crowding distance, simulated binary crossover, polynomial mutation and feasibility-first constraint domination. The welded-beam model supplies fabrication cost and tip deflection as a built-in two-objective trade-off.

Custom models are persisted separately in `configs/custom_engineering_problems.json`. Their objective and constraint expressions are parsed through a restricted AST expression language; imports, attributes, comprehensions, statements and arbitrary function calls are rejected.

Engineering search artifacts are written beneath `results/engineering/` with an `engineering_result.json` and a directory provenance manifest. This is a local archive with tamper-evident hashes, not a publisher signature.


## v0.11.0 Advanced Experimental Research

The `research` package runs parameter studies independently from the classical batch archive. A study expands its declared factor values into deterministic configuration variants and pairs each variant with a common seed sequence. The algorithm constructor signature is the source of truth for supported parameter names; constructor validation is not bypassed.

`run_research_study` supports five designs: one-factor sensitivity, finite candidate tuning, two-factor interaction grids, general configuration ablation and seed robustness. Independent tasks may run through a bounded `ThreadPoolExecutor`. The main thread collects completed tasks and atomically updates `checkpoint.json`, preserving deterministic task ordering in final observations. Resume verifies a SHA-256 hash of the saved normalized configuration and skips completed task indices.

`statistics.inference` provides percentile bootstrap intervals for means and paired mean differences, paired Cohen's dz/Hedges' gz, and independent-sample effect-size helpers. Archived experiment Analytics uses these helpers to extend the existing Wilcoxon/Friedman/Holm/rank-biserial evidence. Small samples and finite candidate tuning remain subject to the limitations documented in `ADVANCED_EXPERIMENTAL_RESEARCH_V0.11.md`.

Parallelism is thread-based and local. The checkpoint format is a recoverable file protocol for a single writer, not a distributed queue or multi-process transactional database.


## v0.12.0 Release validation

`validation.release_audit` is a deterministic implementation-contract gate over the built-in catalogs. It checks all declared classical optimum vectors against their objective metadata and runs every built-in optimizer against every built-in classical benchmark at a fixed dimension, seed and NFE budget. It validates bounds, exact NFE, result identity, finite fitness, recomputed objective agreement and monotonic best-so-far traces. A separate repeatability pass compares fixed-seed positions, fitness and traces on Sphere, Rastrigin and Rosenbrock.

The audit excludes third-party plugins and optional CEC providers. Passing it is not evidence of global convergence or comparative performance. `scripts/package_release.py` builds a sorted, fixed-timestamp ZIP, verifies version metadata and safe archive paths, rejects symlinks and private-key markers, and writes a SHA-256 sidecar. Cross-platform claims are reserved for the configured CI matrices; local checks cannot substitute for completed external runs.


## v0.13.0 CEC and engineering expansion

The optional CEC integration uses the public `opfunu` import and provider class-discovery interface from the separately installed `opfunu-core` distribution. The adapter exposes the 11 CEC years documented by that provider, records distribution/version/license metadata and keeps per-function skip diagnostics. `morp-cec-audit` checks provider bounds, finite seeded probes, repeatability and supplied optimum-vector agreement. This is not an independent implementation audit of official CEC data files, transformations or competition tracks.

The built-in engineering catalog now contains eight formulations, adding Gear Train Design and Tubular Column Design to the six models introduced in v0.10. Gear Train uses an exhaustive finite-domain reference; Tubular Column stores a feasible active-constraint candidate for its documented constants. See `CEC_AND_ENGINEERING_V0.13.md` for equations, provider setup and scientific boundaries.


## v0.14.0 Advanced Engineering expansion

The engineering registry adds I-Beam Design, Multi-Disc Clutch Brake, Piston Lever Design, smooth three-unit Economic Load Dispatch and its non-convex valve-point variant. I-Beam and Multi-Disc Clutch Brake expose two objectives to the existing NSGA-II runner; the additional objectives are documented MORP extensions of the single-objective benchmark formulations. The ELD smooth reference is a KKT equal-incremental-cost solution for the declared no-loss quadratic model. The valve-point variant deliberately has no declared global optimum.

`engineering.benchmark_audit` checks all built-in models at repaired midpoints, deterministic repeated evaluations and declared reference designs. Its JSON/Markdown reports include a SHA-256/Merkle provenance manifest. Passing the audit establishes implementation-contract and regression consistency for the stated equations; it does not certify engineering codes, every literature variant, or global optimality.

Full AC/DC OPF, complete TEMA heat-exchanger rating, chemical process synthesis and finite-element structural optimization remain outside v0.14.0 because the complete datasets and equation systems are not integrated.


## v0.15.0 Dynamic registry metadata foundation

`metaheuristic_lab.metadata` owns the shared namespaced tag taxonomy, parameter-schema validation, conservative capability descriptors and record filters. Algorithm records expose tags, capabilities and JSON-safe parameter schemas. Entry-point algorithm plugins may provide `morp_metadata` with `tags`, `capabilities` and `parameters`; plugin-declared capabilities are preserved as declarations rather than independently certified claims.

Continuous benchmark records expose stable IDs, suite IDs, tag provenance and optional CEC year/function/track metadata. CEC tracks are only listed when the external provider declares them. Missing provider attributes do not imply a hybrid/composition landscape or non-separability. The optional provider remains external.

The API exposes `/api/v1/metadata/tags`, `/api/v1/registry/overview` and `/api/v1/cec/catalog`. Algorithm and benchmark listing endpoints support query and tag filters. The current web UI has not yet been converted to use these filters, and the current batch runner still uses its existing algorithm × benchmark × run schema. Multi-suite experiment plans and full GUI explorer integration are later increments.

The common metadata vocabulary does not erase the current execution-contract boundaries: built-in optimizers still use single-objective continuous `ContinuousProblem`, while constrained engineering problems remain on their separate engineering solver path.


## v0.16.0 CEC and multi-benchmark discovery

The benchmark suite catalog now includes the built-in Classical suite, provider-supported CEC year choices and suites discovered from registered `morp.benchmarks` entry points. Plugin suite counts, provider identifiers and license notes are derived from actual registered problem metadata. Optional CEC year entries remain visible when the provider is unavailable, but are marked non-executable.

The benchmark discovery API supports repeated suite, CEC year, Function ID and Track filters, along with exact landscape/separability metadata filters and the shared Tag taxonomy. The CEC catalog only loads selected years and exposes Track labels only when the installed provider declares them.

The web Function Explorer now allows simultaneous suite selection, CEC-year loading, metadata-driven landscape/separability filters, provider-declared Track filters and per-function inclusion in the existing Experiment Studio. The current batch runner remains the execution contract; v0.16.0 does not add persisted universal experiment plans or Track-specific multiobjective/discrete CEC execution.


## v0.17.0 Universal Experiment Builder

`experiments.planner` expands selected algorithm IDs, registered benchmark names and dimensions into an explicit preflight matrix. It checks that each selected benchmark exists at every requested dimension, verifies the algorithm's declared single-objective/continuous/`ContinuousProblem` execution boundary, validates minimum population constraints and calculates total run and aggregate-NFE budgets. The planner is a preflight contract check; it is not a performance or scientific-validity certificate.

The `/api/v1/experiments/plan` endpoint returns the matrix and per-cell diagnostics without launching an optimizer. Both synchronous and background execution routes run the same planner and reject incompatible or over-budget designs. The request keeps the legacy `dimension` field and accepts an optional unique `dimensions` list (up to 20 values), so existing clients remain compatible.

The batch engine creates one task for each algorithm × benchmark × dimension × seed. Each run and convergence row records its dimension. Summary aggregation includes dimension, and archived Analytics uses a dimension-qualified benchmark key when more than one dimension is present; paired tests and convergence curves therefore remain within a single benchmark/dimension condition. Same seed values are reused across algorithms within each benchmark and dimension.

Numeric parameter overrides are accepted per selected algorithm and validated against the built-in parameter catalog or the registered plugin parameter schema. Saved algorithm profiles remain valid selections and can be overridden within an experiment without mutating the saved profile. The GUI exposes the per-algorithm schema fields, multi-dimension entry, server-side matrix preview and active-dimension progress.

Execution remains limited to the current single-objective continuous `ContinuousProblem` optimizer contract. Multiobjective/discrete CEC Tracks and constrained engineering models remain outside this runner and must use compatible dedicated execution contracts rather than being silently coerced.


## Plugin ecosystem and activation policy (introduced in v0.20.0)

The plugin manager discovers installed `morp.algorithms`, `morp.benchmarks` and `morp.engineering` entry points through `importlib.metadata` without importing their targets. It reports package distribution/version/license metadata only when the installed distribution declares it. A local policy file at `results/plugin_policy.json` stores explicit disable decisions; third-party plugins remain enabled by default for backward compatibility. Each registry consults this policy before `EntryPoint.load()`, so disabled extensions are not imported during subsequent discovery. The API exposes a unified inventory and a state endpoint. It does not install packages, download source, accept executable uploads or certify plugin safety/scientific validity. Because enabled Python entry points are executable code and the local API has no authentication, operators must review extensions and must not expose the workspace API to untrusted networks.


## v1.0.0 unified multiobjective quality layer

The engineering problem contract already supports real, integer, binary and stepped-discrete variables, named objectives and scaled constraints. The v1.0.0 release makes the multiobjective surface more directly consumable: `/api/v1/optimization/multiobjective/run` aliases the existing NSGA-II execution route, and `/api/v1/optimization/multiobjective/metrics` evaluates an explicitly supplied approximation set. The quality layer computes exact hypervolume in one and two dimensions and seeded Monte-Carlo estimates for three or more objectives (including standard error and an approximate 95% interval). GD, IGD, additive epsilon and coverage are emitted only when a reference front is supplied. Hypervolume is emitted only when a strictly worse reference point is supplied. NSGA-II uses uniform crossover and bit-flip mutation for binary variables; real/integer/discrete variables use bounded SBX/polynomial variation followed by variable repair.

The v1.0.0 release does not bundle proprietary or optional CEC datasets, does not claim that engineering benchmarks exhaust all optimization domains, and does not infer a true Pareto front from heuristic output. GD/IGD/epsilon/coverage are meaningful only relative to the reference front provided by the caller. Monte-Carlo hypervolume is approximate and must be reported with its seed/sample count/error. Full browser E2E and external CI are environment-dependent release checks.


## v1.1.0 Algorithm Studio and algorithm expansion

The optimizer registry now exposes 16 first-party continuous single-objective methods. Eight new method classes live in `algorithms/expanded.py`; their equations, parameters, pseudocode and paper references are attached to the registry records. `operators.py` contains reusable initializers, selection, mutation and boundary-repair helpers. These methods are bounded heuristic variants with explicit NFE accounting; they are not proofs of convergence or universal superiority.

Algorithm Studio persists user projects and immutable source snapshots beneath `user_data/algorithm_projects/`. It records selected operator specifications, generates an editable starter optimizer, provides static AST inspection and exports project ZIPs. User code is not executed by the local API and custom project snapshots are not automatically inserted into the experiment registry. The operator composer generates executable starter code only for its initialization, selection, mutation and boundary-repair selections; other component selections remain design metadata until their adapters are wired.

The MATLAB converter handles a conservative syntax subset and emits unsupported-line diagnostics. Numerical equivalence is checked only against paired output arrays supplied by the user; no universal equivalence proof is claimed. Optional AI review uses an explicitly configured compatible endpoint and sends code only after a user action.
