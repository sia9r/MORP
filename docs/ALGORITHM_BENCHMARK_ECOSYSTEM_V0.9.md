# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-44D6447E4E5A2EF4

# MORP v0.9.0 — Algorithm & Benchmark Ecosystem

## Scope

This release expands the executable built-in optimizer catalog and classical benchmark catalog, introduces Python entry-point discovery for third-party algorithms and benchmarks, and adds an optional OPFUNU-backed CEC adapter.

A registered or executable implementation is not automatically a scientifically validated implementation. Publication-quality studies still require independent code review, a defensible protocol, correct budget settings, and comparison against trusted reference implementations.

## Built-in algorithms

| ID | Method | Family | Implementation details |
|---|---|---|---|
| `RandomSearch` | Random Search | Baseline | Uniform independent sampling; retained as a pipeline smoke-test baseline. |
| `PSO` | Particle Swarm Optimization | Swarm | Global-best PSO with linearly decreasing inertia. |
| `DE` | Differential Evolution | Evolutionary | DE/rand/1/bin with clipping and greedy one-to-one selection. |
| `GWO` | Grey Wolf Optimizer | Swarm | Alpha/beta/delta leadership and linearly decreasing control parameter. |
| `WOA` | Whale Optimization Algorithm | Swarm | Encircling, random-whale search and logarithmic-spiral movement. |
| `ABC` | Artificial Bee Colony | Swarm | Employed, onlooker and scout phases; greedy source replacement and abandonment counter. |
| `GA` | Real-coded Genetic Algorithm | Evolutionary | Elitism, tournament selection, BLX-alpha crossover and coordinate-wise Gaussian mutation. |
| `SA` | Simulated Annealing | Trajectory | Gaussian neighbourhood proposals, Metropolis acceptance and geometric cooling. |

All methods implement the common `OptimizationAlgorithm.optimize(problem, seed, max_evals, progress_callback)` contract. The centralized `ObjectiveEvaluator` is used by built-ins to enforce the exact NFE budget. Population methods report the existing normalized population-diversity metric; single-solution SA marks population diversity as not applicable.

Boundary handling is explicit: built-in population methods clip generated positions to the problem bounds, while Random Search samples directly from the bounded domain. This is an implementation choice, not a universal recommendation for every algorithm or problem.

The GA entry is a specific real-coded operator configuration. It is not a binary GA and does not imply support for all genetic-algorithm operators. The ABC selection probability uses shifted objective values so the minimization implementation can handle positive and negative objective values. The SA temperature is objective-scale-sensitive and should be tuned for the objective magnitude.

## Built-in classical functions

The built-in catalog contains 17 executable functions:

1. Sphere
2. Rosenbrock
3. Rastrigin
4. Ackley
5. Griewank
6. Schwefel 2.26
7. Zakharov
8. Levy
9. Dixon–Price
10. Styblinski–Tang
11. Sum Squares
12. Bent Cigar
13. Discus
14. Salomon
15. Alpine 1
16. HappyCat
17. Elliptic

Each function exposes its equation, dimension, scalar/per-coordinate bounds, reference optimum, optimum vector, landscape metadata and plot-window note. The benchmark explorer uses a two-coordinate slice. When a reference vector is available, all other coordinates are fixed at that vector; this is not a full-dimensional visualization.

For Dixon–Price, the global optimum is coordinate-dependent:

\[
x_1^* = 1,\qquad x_i^* = 2^{-1+2^{-(i-1)}}\quad (i=2,\ldots,D).
\]

For Schwefel 2.26 and Styblinski–Tang, the stored reference objective is evaluated at the implemented reference vector to avoid inconsistent hard-coded dimension-specific objective values. Numerical tests check each stored reference vector against the implemented objective.

## Optional CEC provider

MORP does not copy CEC source code or data files into this release. The optional OPFUNU adapter discovers classes through OPFUNU's public class-discovery interface and wraps provider objects as `ContinuousProblem` instances.

The adapter targets these suites:

- CEC 2005
- CEC 2014
- CEC 2017
- CEC 2019
- CEC 2020
- CEC 2022

The provider may expose fewer functions for a requested dimension. Classes that cannot be instantiated at that dimension, do not expose usable bounds/reference metadata, or fail the available `x_global` versus `f_global` consistency check are skipped. The API reports suite status at the requested dimension. A suite marked available means that compatible provider classes were discovered and wrapped; it does not mean MORP has independently certified the provider's source code, data files, or every benchmark definition.

OPFUNU's documentation lists these CEC years and describes the public class-discovery and benchmark-object interface (`get_functions_based_classname`, `evaluate`, `lb`, `ub`, `f_global`, `x_global`, and LaTeX metadata). The project is licensed GPL-3.0 and requests citation of its 2024 paper. It is not a MORP dependency and is not included in the MORP archive. The current PyPI OPFUNU 1.0.4 metadata declares Python `>=3.7,<3.12`; that overlaps MORP's Python requirement only for Python 3.10 and 3.11. Python 3.12+ users need a different compatible provider/plugin or a separately maintained fork; do not assume `pip install opfunu` will work on every supported MORP Python runtime. Review the exact provider release license and Python requirements before installation or redistribution.

References:

- OPFUNU documentation: <https://opfunu.readthedocs.io/en/stable/>
- OPFUNU PyPI metadata and citation request: <https://pypi.org/project/opfunu/>
- OPFUNU paper: Nguyen Van Thieu (2024), *Opfunu: An Open-source Python Library for Optimization Benchmark Functions*, Journal of Open Research Software, DOI: <https://doi.org/10.5334/jors.508>
- CEC 2017 problem-definition report: Awad et al. (2016), *Problem Definitions and Evaluation Criteria for the CEC 2017 Special Session and Competition on Single Objective Bound Constrained Real-Parameter Numerical Optimization*. The optional OPFUNU provider is responsible for its own implementation/data lineage.

## Python plugin contracts

MORP discovers Python package entry points. Install the plugin package into the same Python environment as MORP, then restart the API process.

### Algorithm plugins

Declare an entry point in the plugin package's `pyproject.toml`:

```toml
[project.entry-points."morp.algorithms"]
my_optimizer = "my_optimizer.morp_plugin:MyOptimizer"
```

The target must be a class or callable factory that returns an `OptimizationAlgorithm`. The class must implement `optimize()` and return `OptimizationResult`. It should use MORP's `ObjectiveEvaluator` for exact NFE accounting and should keep all random state local to the supplied seed.

Optional class metadata may be supplied as attributes (`name`, `family`, `description`) or through a `morp_metadata` dictionary. Supported descriptive keys are `family`, `description`, `role`, `display_name`, `equation`, `update_rule`, `pseudocode`, `complexity`, and `scientific_note`. Third-party plugin metadata is displayed as declared by the plugin and is not independently authenticated by MORP. Third-party plugins do not expose editable profile parameters through the built-in profile store in this release.

### Benchmark plugins

Declare an entry point:

```toml
[project.entry-points."morp.benchmarks"]
my_benchmark_suite = "my_benchmarks.provider:build_benchmarks"
```

The target must be callable as `build_benchmarks(dimension=<int>)` and return `dict[str, ContinuousProblem]`. Names must be unique across the active registry. A `ContinuousProblem` should include valid bounds, a finite scalar objective and reference metadata. Recommended metadata keys are `suite`, `equation`, `description`, `landscape`, `separability`, `convexity`, `smoothness`, `optimum_position`, `optimum_coordinate`, `optimum_vector`, `visualization_bounds`, and `plot_note`.

### Discovery and API

- `GET /api/v1/algorithms` lists built-in algorithms, discovered algorithm plugins and saved numerical profiles.
- `GET /api/v1/benchmarks?dimension=D` lists built-in and currently discoverable benchmark functions.
- `GET /api/v1/benchmarks/suites?dimension=D` reports suite availability at the requested dimension.
- `GET /api/v1/plugins` reports algorithm/benchmark plugin diagnostics and the entry-point group names.

A plugin that fails to load must not prevent MORP's built-in catalog from starting. Failed plugin entry points are reported by the plugins endpoint.

## Known limitations in v0.9.0

- CEC provider code and data are external and are not bundled. Numerical certification of every CEC year/function/dimension is not claimed.
- The OPFUNU adapter has a mocked integration test in this release; OPFUNU itself was not installed in the build environment, so live CEC function instantiation was not executed in this build.
- The Python suite and source compile checks ran successfully. The TypeScript source passed a syntax/type pass with temporary dependency declarations, but npm dependencies could not be installed in this environment; the full Vite production build remains unverified until GitHub Actions or a network-enabled build runs.
- Ruff was unavailable in the build environment, so `ruff check` remains a CI verification item.
- The new built-in optimizers have deterministic budget, bounds and reproducibility tests. These tests are not a substitute for independent implementation verification or a comparative research study.
- The benchmark catalog is continuous and single-objective. General mixed-variable, constrained, multi-objective and engineering benchmark ecosystems remain future work.
- The existing ablation workflow remains PSO-specific.
