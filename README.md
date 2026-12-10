<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-9BD82326960A7C3B
-->

<div align="center">
  <img src="assets/readme-hero.svg"
       alt="Metaheuristic Optimization Research Lab — from algorithm ideas to reproducible scientific evidence"
       width="100%">
</div>

<p align="center">
  <strong>Language:</strong> English ·
  <a href="README.fa.md">فارسی</a>
</p>

<h1 align="center"><code>MORP</code></h1>

<h3 align="center">Metaheuristic Optimization Research Platform</h3>

<p align="center">
  <strong>Design algorithms. Build experiments. Inspect search behavior.
  Evaluate evidence. Reproduce results.</strong>
</p>

<p align="center">
  <a href="https://github.com/sia9r/MORP/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/sia9r/MORP/actions/workflows/ci.yml/badge.svg">
  </a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="License Apache 2.0" src="https://img.shields.io/badge/License-Apache--2.0-2ea44f.svg">
  <img alt="Interface Local Web App" src="https://img.shields.io/badge/Interface-Local%20Web%20App-7c3aed">
  <img alt="Research Software" src="https://img.shields.io/badge/Focus-Reproducible%20Research-0f766e">
  <img alt="Development status" src="https://img.shields.io/badge/Status-v1.0.0%20Integrated%20Release-2ea44f">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#current-capabilities">Current capabilities</a> ·
  <a href="docs/ALGORITHM_BENCHMARK_ECOSYSTEM_V0.9.md">Plugin ecosystem</a> ·
  <a href="#scientific-workflow">Scientific workflow</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#citation">Citation</a>
</p>

---

## Current release: v1.0.0 — Unified Research Optimization Platform

MORP v1.0.0 consolidates the 0.21–0.26 roadmap into one integrated release. It retains the existing experiment planner, workflow library, plugin activation policy, engineering formulations, mixed-variable repair, feasibility-first NSGA-II and statistical analysis. This release adds a unified multiobjective optimization API surface and explicit Pareto-quality indicators: exact hypervolume for one and two objectives, seeded Monte-Carlo hypervolume with a reported standard error for three or more objectives, generational distance, inverted generational distance, additive epsilon and coverage. NSGA-II variation now treats binary variables with uniform crossover and bit-flip mutation, while other supported variable types continue to use bounded simulated-binary/polynomial operators followed by declared variable repair. These indicators describe the supplied approximation set; reference-front indicators require an explicit reference front, and no heuristic result is represented as proof of global optimality. Optional CEC data/providers remain externally supplied and are not certified by MORP.

The workflow library preserves the v0.17 experiment matrix and v0.18 workspace shell. It is a reusable configuration library, not a multi-user cloud project manager or a result-file backup system. See [`docs/WORKFLOW_LIBRARY_V0.19.md`](docs/WORKFLOW_LIBRARY_V0.19.md) and [`docs/RELEASE_VALIDATION_V0.19.md`](docs/RELEASE_VALIDATION_V0.19.md).

### Previous release: v0.20.0 — Plugin Ecosystem & Provider Manager

v0.20.0 added a unified metadata inventory and local activation policy for installed algorithm, benchmark and engineering entry-point plugins. It surfaces provider availability and diagnostics without installing third-party packages or importing disabled plugin targets. See [`docs/PLUGIN_MANAGER_V0.20.md`](docs/PLUGIN_MANAGER_V0.20.md).

### Previous release: v0.19.0 — Reusable Research Workflow Library

v0.19.0 added reusable, validated experiment configurations with local JSON persistence, schema versioning, tags and import/reload support. It is a configuration library, not a cloud project manager. See [`docs/WORKFLOW_LIBRARY_V0.19.md`](docs/WORKFLOW_LIBRARY_V0.19.md).

### Previous release: v0.18.0 — Dynamic GUI / UI / UX & Analytics

v0.18.0 added persistent light/dark themes, an English/Persian shell-language switch with RTL/LTR document direction, responsive mobile navigation, a Ctrl/⌘+K quick page switcher, accessibility improvements and live workspace inventory metrics. The Persian switch localized the shell and navigation, not every scientific page. See [`docs/WORKSPACE_UI_UX_V0.18.md`](docs/WORKSPACE_UI_UX_V0.18.md) and [`docs/RELEASE_VALIDATION_V0.18.md`](docs/RELEASE_VALIDATION_V0.18.md).

### Previous release: v0.15.0 — Dynamic Registry & Metadata Foundation

v0.15.0 established the shared tag taxonomy, stable algorithm/benchmark IDs, parameter schemas, capability descriptors and registry-discovery APIs used by the v0.16 Explorer. See [`docs/DYNAMIC_REGISTRY_FOUNDATION_V0.15.md`](docs/DYNAMIC_REGISTRY_FOUNDATION_V0.15.md).

### Previous release: v0.14.0 — Advanced Engineering & Power-System Benchmarks

v0.14.0 expanded the built-in engineering registry from eight to thirteen executable models with I-Beam, Multi-Disc Clutch Brake, Piston Lever and two three-unit Economic Load Dispatch formulations. It added a dedicated engineering catalog audit and documented the limitations of the new formulations. See [`docs/ENGINEERING_EXPANSION_V0.14.md`](docs/ENGINEERING_EXPANSION_V0.14.md).

### Previous release: v0.13.0 — CEC & Engineering Benchmark Expansion

v0.13.0 expanded the optional CEC provider adapter to 11 documented years and added Gear Train Design and Tubular Column Design. Provider-backed CEC remained external and was not independently certified. See [`docs/CEC_AND_ENGINEERING_V0.13.md`](docs/CEC_AND_ENGINEERING_V0.13.md).

### Previous release: v0.12.0 — Final Validation & Publication Readiness

v0.12.0 added `morp-audit` for declared optimum checks across 17 classical functions, an 8 × 17 optimizer/benchmark contract matrix, fixed-seed repeatability checks, deterministic ZIP packaging and SHA-256 release checksums. See [`docs/RELEASE_VALIDATION_V0.12.md`](docs/RELEASE_VALIDATION_V0.12.md).

### Previous release: v0.11.0 — Advanced Experimental Research

v0.11.0 added a reproducible Research Lab for sensitivity, finite candidate tuning, two-factor interactions, generic configuration ablation and seed robustness. It introduced common-seed comparisons, atomic checkpoints and resume, bounded parallel workers, bootstrap confidence intervals and paired effect sizes. See [`docs/RELEASE_VALIDATION_V0.11.md`](docs/RELEASE_VALIDATION_V0.11.md).

### Previous release: v0.10.0 — Engineering Optimization Lab

v0.10.0 added a constrained engineering-design layer connected to MORP's eight built-in optimizers. The executable catalog contains six benchmark formulations: pressure vessel, tension/compression spring, welded beam, three-bar truss, cantilever beam and speed reducer. Design variables support real, integer, binary and stepped-discrete repair; constraints preserve raw residuals and use declared scales for normalized violation reporting.

The Engineering API provides problem discovery, constrained single-objective search, NSGA-II Pareto search and a safe expression-based custom-problem builder. The Engineering Optimization Lab GUI includes problem selection, variable and constraint definitions, solver settings, feasibility audit, Pareto plot and custom-model editor. Formulations and limitations are documented in [`docs/ENGINEERING_OPTIMIZATION_LAB_V0.10.md`](docs/ENGINEERING_OPTIMIZATION_LAB_V0.10.md).

### Previous release: v0.9.0 — Algorithm & Benchmark Ecosystem

v0.9.0 expands the executable optimizer library to eight built-in methods: Random Search, global-best PSO, DE/rand/1/bin, Grey Wolf Optimizer (GWO), Whale Optimization Algorithm (WOA), Artificial Bee Colony (ABC), a documented real-coded Genetic Algorithm (GA), and Simulated Annealing (SA). Each implementation has a shared optimizer contract, deterministic seed handling, exact objective-evaluation accounting, bounds handling, result metadata and a documented parameter schema where applicable.

The built-in classical suite now contains 17 executable functions, including Schwefel, Zakharov, Levy, Dixon–Price, Styblinski–Tang, Sum Squares, Bent Cigar, Discus, Salomon, Alpine 1, HappyCat and Elliptic in addition to the original five. Each function has an explicit domain, reference optimum and explorer metadata; the Dixon–Price, Schwefel and Styblinski–Tang reference vectors/values are calculated or checked against their implemented formula.

The extension mechanism discovers third-party Python entry points in `morp.algorithms` and `morp.benchmarks`. The one-click launcher offers to install the separate `opfunu-core` provider on first run (or it can be installed with `pip install -e ".[cec]"`). After approval, all provider-documented CEC years are selected in the Explorer by default: 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022, subject to provider and dimension compatibility. Provider code/data are **not bundled** with MORP; the provider is GPL-3.0-only and users must review its license and cite its source as applicable. MORP's adapter currently exposes compatible continuous scalar single-objective functions, not every CEC track. The adapter checks provider-declared global values against supplied optimum vectors when available. Provider-backed CEC implementations remain identified as third-party and are not represented as MORP-authored or independently certified benchmark code.

See [`docs/ALGORITHM_BENCHMARK_ECOSYSTEM_V0.9.md`](docs/ALGORITHM_BENCHMARK_ECOSYSTEM_V0.9.md) for the algorithms, classical functions, optional CEC provider, plugin contracts and scientific limitations. The executed checks and pending validations are recorded in [`docs/RELEASE_VALIDATION_V0.9.md`](docs/RELEASE_VALIDATION_V0.9.md).

### Previous release: v0.8.0 — ProofMark & Research Report Studio

v0.8.0 adds a working Research Report Studio. Completed experiments whose source provenance manifest verifies can be converted into print-ready PDF reports with a visible diagonal watermark, report-ID footer, QR proof payload and PDF metadata. Each report includes `report.proof.json` with the source experiment Merkle root and the final PDF SHA-256, plus a separate report-folder provenance manifest. Optional Ed25519 signing is supported through the command line. PNG/JPEG charts can receive a subtle visible ProofMark and a non-rendered metadata marker. These marks can be removed; retain a trusted proof package or signed manifest for integrity checks.

Open **Reports** in the web interface to generate, download and verify reports. See [`docs/PROOFMARK_REPORT_STUDIO_V0.8.md`](docs/PROOFMARK_REPORT_STUDIO_V0.8.md) for the API, CLI, verification semantics and limitations.

### Previous release: v0.7.0 — Provenance & Ownership Core

The v0.7.0 release adds a Provenance Center and cryptographic integrity manifests for project snapshots and experiment outputs. Each new experiment stores SHA-256 file digests and a path-bound Merkle root; a verifier reports changed, missing and unexpected artifacts. SPDX metadata and deterministic MORP-File-ID markers cover comment-capable files, with REUSE DEP5 and manifest-derived IDs for formats such as JSON. Optional Ed25519 signatures can authenticate a manifest when the public key is independently trusted. These features support attribution and integrity checks; they do not prevent copying or make a manifest tamper-proof by itself. See [`docs/PROVENANCE_AND_OWNERSHIP.md`](docs/PROVENANCE_AND_OWNERSHIP.md).

The v0.7.0 release also adds an Experiment Analytics workspace that reads archived run-level data and produces aligned mean/median convergence curves, interquartile summaries, normalized population-diversity curves for population-based methods, per-benchmark descriptive ranks, and overall average ranks. For each benchmark, paired Wilcoxon tests are matched by seed and their p-values are Holm-adjusted within that benchmark. Friedman omnibus tests use only seeds common to every compared algorithm.

MORP also adds a controlled PSO component-ablation job: baseline global-best PSO, no inertia/velocity-memory term, no personal-best (cognitive) attraction, and no global-best (social) attraction. The same seed sequence, benchmarks, dimension, evaluation budget and base parameters are used across variants, with one component disabled per ablation variant. Each study archives its design and parameter snapshot.

The analytics service can generate `analytics.json` and a concise `analysis_report.md` from completed experiment outputs. Population diversity is explicitly unavailable for Random Search because it does not maintain a persistent population. The ablation workflow is currently specific to the implemented global-best PSO; it is not generic ablation support for every optimizer.

The one-click launchers bootstrap the project-local Python environment and frontend dependencies. Python 3.10+ and Node.js 20+ remain system prerequisites.

See [`docs/EXPERIMENT_ANALYTICS_ABLATION_V0.6.md`](docs/EXPERIMENT_ANALYTICS_ABLATION_V0.6.md) for metric definitions, statistical pairing rules, ablation scope and interpretation limits.

## The idea

Metaheuristic research is rarely just about implementing an optimizer. A defensible study also needs trustworthy benchmark definitions, controlled evaluation budgets, independent runs, transparent constraint handling, convergence diagnostics, statistical comparisons, ablation experiments, and traceable results.

`MORP` is being developed to bring those activities into one extensible, local-first research workspace.

It is intended for researchers and developers working in:

- Computational intelligence and metaheuristic optimization
- Evolutionary computation and swarm intelligence
- Continuous, discrete, constrained, and multi-objective optimization
- Benchmark-suite evaluation, including CEC competitions
- Mechanical, structural, electrical, energy, and process optimization
- Algorithm design, hybridization, ablation, and parameter studies
- Reproducible computational experiments and scientific reporting

> **Research principle:** a feature is not considered scientifically validated merely because it runs. Its formulation, implementation, provenance, evaluation protocol, and limitations must be documented and tested.

## Project status — v1.0.0 integrated baseline

MORP v1.0.0 is the first integrated release after the v0.20.0 Plugin Manager. It consolidates the earlier 0.21–0.26 roadmap areas where the underlying capabilities were already present, and adds a unified multiobjective API and Pareto-quality indicator layer. A major version number does **not** mean every optimization family, CEC track, engineering discipline or third-party solver is implemented or scientifically certified.

| Area | Available in v1.0.0 | Explicit limits |
|---|---|---|
| Optimizers and classical suite | Eight built-in optimizers and 17 executable classical minimization functions; stable registries, metadata, tags and parameter schemas | Independent cross-implementation certification and broader optimizer collections remain future work |
| Engineering problem model | 13 executable formulations; real, integer, binary and stepped-discrete variables; scaled inequality/equality constraints; custom safe-expression models; one or multiple minimization objectives | Discrete/integer operators use bounded continuous variation followed by repair; this is not specialized combinatorial search. The catalog is not comprehensive or a safety/code design tool |
| Multiobjective optimization | NSGA-II with feasibility-first constraint domination; binary uniform crossover and bit-flip mutation; unified run API; exact 1-D/2-D hypervolume and seeded Monte-Carlo 3D+ hypervolume; GD, IGD, additive epsilon, spacing and coverage | NSGA-II is the built-in multiobjective solver. No true reference Pareto front is assumed; GD/IGD/epsilon/coverage require an explicit user-supplied reference front. Monte-Carlo hypervolume is approximate |
| CEC and benchmark providers | Optional OPFUNU-core provider adapter for 11 documented competition years; multi-suite discovery, Function ID and Track metadata filters | CEC data/provider remain external and are not independently certified by MORP. Track-specific multiobjective/discrete CEC execution is not included |
| Experiments and workflows | Preflight experiment matrix, multiple algorithms/benchmarks/dimensions, per-algorithm parameter schemas, background jobs, reusable workflow library and plugin activation manager | No distributed scheduler, collaborative cancellation, cloud multi-user workspace or universal workflow graph executor |
| Statistics and research analysis | Paired Wilcoxon, Friedman, Holm adjustment, bootstrap intervals, paired effect sizes, sensitivity/tuning/interaction/ablation/robustness studies and run-level analytics | Inference remains protocol- and benchmark-dependent; cross-benchmark pooling is not automatically justified |
| Reporting and provenance | ProofMark research PDF workflow, SHA-256 manifests, path-bound Merkle roots, optional Ed25519 signatures, release and engineering audits | Hosted transparency logs, PAdES/C2PA and long-term archival certification are not included |
| Web workspace | Local React/TypeScript workspace, Experiment Studio, Workflow Library, Plugin Manager, analytics and Persian RTL localization across the main scientific pages | Provider-authored descriptions and scientific identifiers may remain in their source language; full browser E2E and CI remain environment-dependent |

### Scientific and release interpretation

- A heuristic NSGA-II front is an approximation from the final population, not proof of the global Pareto front or global optimality.
- Hypervolume requires a strictly worse reference point. In three or more objectives, MORP estimates it with seeded Monte-Carlo sampling and reports the sample count, standard error and an approximate 95% interval.
- GD, IGD, additive epsilon and coverage are only computed when a reference front is supplied. Objective scaling and the validity of that reference front materially affect interpretation.
- CEC provider code/data are external; optional provider execution was not performed in the v1.0.0 build environment.
- The v1.0.0 validation run passed 426 Python tests, the 177-check classical audit and the 40-check engineering audit. Ruff, wheel build, frontend production build, browser E2E and external GitHub CI were not run in the available environment. See [`docs/RELEASE_VALIDATION_V1.0.md`](docs/RELEASE_VALIDATION_V1.0.md).

## Current capabilities

### 1. Optimization core

The current core provides:

- A bounded continuous-problem abstraction for the built-in scalar optimizers
- An engineering optimization problem contract with real, integer, binary and stepped-discrete variables, named objectives and scaled constraints
- Dimension and finite-input validation during objective evaluation
- Lower- and upper-bound metadata and variable-specific repair
- A common optimizer interface plus a feasibility-first NSGA-II multiobjective path
- A result object containing the best position, best fitness, NFE, runtime, convergence trace, seed, algorithm name, and problem name

The interfaces are deliberately small at this stage so that additional variable types, constraints, and algorithm families can be introduced without coupling the scientific layer to the web application.

### 2. Executable classical benchmarks

The built-in registry exposes 17 minimization functions:

| Function | Search domain | Global optimum value | Common landscape characteristic |
|---|---:|---:|---|
| Sphere | `[-100, 100]^D` | `0` | Unimodal, separable |
| Rosenbrock | `[-30, 30]^D` | `0` | Narrow curved valley |
| Rastrigin | `[-5.12, 5.12]^D` | `0` | Highly multimodal, separable |
| Ackley | `[-32.768, 32.768]^D` | `0` | Multimodal with a broad nearly flat region |
| Griewank | `[-600, 600]^D` | `0` | Multimodal with product interactions |
| Schwefel 2.26 | `[-500, 500]^D` | `0` | Deceptive multimodal; distant optimum |
| Zakharov | `[-5, 10]^D` | `0` | Unimodal, coupled |
| Levy | `[-10, 10]^D` | `0` | Multimodal |
| Dixon–Price | `[-10, 10]^D` | `0` | Unimodal, coordinate-coupled valley |
| Styblinski–Tang | `[-5, 5]^D` | `≈ −39.1661657D` | Separable multimodal polynomial |
| Sum Squares | `[-10, 10]^D` | `0` | Separable, anisotropic quadratic |
| Bent Cigar | `[-100, 100]^D` | `0` | Extremely ill-conditioned quadratic |
| Discus | `[-100, 100]^D` | `0` | Extremely ill-conditioned quadratic |
| Salomon | `[-100, 100]^D` | `0` | Radially multimodal |
| Alpine 1 | `[-10, 10]^D` | `0` | Separable, nonsmooth multimodal |
| HappyCat | `[-2, 2]^D` | `0` | Non-separable, non-convex |
| Elliptic | `[-100, 100]^D` | `0` | Separable, ill-conditioned quadratic |

The default registry dimension is `D = 30`. Other dimensions can be requested for supported functions.

The optimum values shown above are reference properties of the mathematical functions. They are not claims about optimizer performance.

### 3. Statistical building blocks

The current implementation includes:

- **Paired Wilcoxon signed-rank test** for genuinely paired observations
- **Friedman test** for three or more related treatments evaluated on common blocks
- **Holm adjustment** for a supplied family of p-values
- **Paired rank-biserial effect size** in the Wilcoxon helper

The Analytics workflow applies these methods benchmark-by-benchmark: paired Wilcoxon samples are matched by seed; Holm correction is applied to the pairwise family within each benchmark; Friedman uses only seeds common to every algorithm in that benchmark. These tests do not justify pooling heterogeneous objective scales.

See [`docs/RESEARCH_PROTOCOL.md`](docs/RESEARCH_PROTOCOL.md) and [`docs/EXPERIMENT_ANALYTICS_ABLATION_V0.6.md`](docs/EXPERIMENT_ANALYTICS_ABLATION_V0.6.md) before interpreting comparisons.

### 4. Experiment analytics and ablation

The v0.6 analysis workflow includes:

- Convergence curves aligned on a common NFE grid, summarized across runs by mean, median and interquartile range
- Population-diversity traces for population-based methods (PSO, DE, GWO, WOA, ABC and GA), normalized to the decision-space bounds
- Per-benchmark mean-fitness ranks and an overall descriptive average rank
- Paired Wilcoxon signed-rank tests matched by seed, rank-biserial effect size and within-benchmark Holm correction
- Friedman omnibus tests using common seed blocks across all algorithms
- On-demand `analytics.json` and `analysis_report.md` artifacts
- PSO-only component ablation: baseline, no inertia, no cognitive term and no social term

The ablation design disables one named PSO component per variant while holding the remaining base parameters and seed protocol fixed. It is not a generic ablation engine for arbitrary algorithms.

### 5. Local web application and API

The local application includes:

- FastAPI backend and React + TypeScript + Vite frontend
- Algorithm, benchmark, experiment, analytics and PSO-ablation workspaces
- Multi-select Experiment Studio with dimension, run count, NFE, population, seed and tolerance controls
- Background experiment and ablation jobs with NFE-level progress polling
- Downloads for raw runs, convergence/diversity, summary, protocol configuration and ablation design
- On-demand analytics JSON and Markdown report artifacts
- API documentation at `/docs`

The web application is designed to run locally in a browser. It is not currently a hosted cloud service and does not require a cloud account to execute the local starter.

---

## Architecture

The scientific core is kept separate from the user interface. The API exposes selected capabilities, while the frontend acts as a client.

```mermaid
flowchart TB
    U["Researcher"] --> UI["React / TypeScript Web UI"]
    UI --> API["FastAPI API"]
    API --> CORE["Scientific Core"]
    CORE --> PROB["Problem & Evaluation"]
    CORE --> ALG["Algorithm Interface"]
    CORE --> BEN["Benchmark Registry"]
    CORE --> ENG["Engineering Interface"]
    CORE --> EXP["Experiment Runner"]
    CORE --> STAT["Statistical Helpers"]
    EXP --> RES["Optimization Result"]
    RES --> ANA["Experiment Analytics & Ablation"] --> RPT["Analysis JSON / Markdown"]
```

### Repository layout

```text
MORP/
├── apps/
│   └── web/                  # React + TypeScript + Vite interface
├── assets/                   # Repository artwork and visual assets
├── configs/                  # Project identity and configuration
├── docs/                     # Architecture and research protocols
├── docs-site/                # Static GitHub Pages landing page
├── scripts/                  # Maintenance utilities
├── src/
│   └── metaheuristic_lab/
│       ├── algorithms/       # Eight built-ins, optimizer contract and plugin registry
│       ├── benchmarks/       # 17 classical functions, optional CEC adapter and plugin registry
│       ├── core/             # Problem, objective evaluator, NFE budget, diversity and result models
│       ├── engineering/      # Engineering problem interface and catalog
│       ├── experiments/      # Single-run and reproducible batch experiment runner
│       ├── reporting/        # Reporting extension point
│       ├── research/         # Research workflow extension point
│       ├── statistics/      # Non-parametric tests and experiment analytics
│       ├── storage/          # Storage extension point
│       └── visualization/    # Visualization extension point
├── tests/                    # Python tests
├── .github/workflows/        # CI and GitHub Pages deployment
├── CITATION.cff
├── CONTRIBUTING.md
├── LICENSE
├── NOTICE
└── pyproject.toml
```

---

## Quick start

### Requirements

| Requirement | Version |
|---|---|
| Python | 3.10 or newer |
| Node.js | 20 or newer |
| npm | Bundled with Node.js |
| Git | Recommended |

### 1. Get the repository

```bash
git clone https://github.com/sia9r/MORP.git
cd MORP
```

### 2. Start MORP with one click

The launchers create the project-local `.venv`, install the Python runtime and frontend packages on first run, start the API and web interface, wait until both are ready, and open the browser. Later launches reuse the installed environments and only refresh dependencies when the project manifests change.

| Operating system | One-click launcher |
|---|---|
| Windows | Double-click `Start MORP.bat` |
| macOS | Double-click `Start MORP.command` (allow it to run if macOS asks) |
| Linux | Run `./start_morp.sh` from the project directory |

Python and Node.js must be installed before the first launch, and an internet connection is needed while dependencies are first downloaded. The launcher installs MORP's project dependencies automatically; it does not install system-level Python or Node.js for you.

When MORP is ready, the browser opens at <http://127.0.0.1:5173>. API documentation is available at <http://127.0.0.1:8000/docs>. Keep the launcher window open while using MORP; close it with `Ctrl+C` to stop both services. The launcher also stops child processes so that Vite or the API is not left running in the background.

For a manual/developer setup, create a virtual environment, install `python -m pip install -e ".[dev]"`, run `npm install` from `apps/web`, and then start with `python -m metaheuristic_lab`.

### CEC benchmark suites — first-run setup

The one-click launcher offers to install the separate OPFUNU-core GPL-3.0-only provider on first run, after displaying its license and supported coverage. Approve the prompt to install it into MORP's isolated `.venv`; if you decline or the download fails, MORP still starts without provider-backed CEC functions. The provider code is not vendored in the MORP source archive. Manual installation is available if you prefer:

```bash
python -m pip install -e ".[cec]"
morp-cec-audit --dimension 10 --probes 5 --output-dir artifacts/cec-audit
```

The audit report distinguishes complete, partial and failed provider coverage. Partial provider support is not independent CEC certification.


---

## Run the current scientific core from Python

After installing the project in editable mode, the following example runs Differential Evolution on Sphere. PSO and Random Search use the same optimizer contract:

```python
from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry

dimension = 30
problem = get_benchmark_registry(dimension)["Sphere"]

result = DifferentialEvolution(population_size=30).optimize(
    problem,
    seed=42,
    max_evals=5_000,
)

print(f"Problem:  {result.problem}")
print(f"Algorithm: {result.algorithm}")
print(f"Best:     {result.best_fitness:.8g}")
print(f"NFE:      {result.nfe}")
print(f"Runtime:  {result.runtime_seconds:.4f} s")
```

This example verifies the current execution path. It is **not** a recommended experimental protocol for comparing state-of-the-art optimizers.

### Current API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Check API availability |
| `GET` | `/api/v1/meta` | Read project metadata |
| `GET` | `/api/v1/algorithms` | List built-in algorithms, discovered algorithm plugins, formulations and local profiles |
| `GET` | `/api/v1/algorithms/{algorithm_id}` | Read one algorithm formulation and parameter schema |
| `POST` | `/api/v1/algorithm-profiles` | Save a validated numerical parameter profile |
| `PUT` | `/api/v1/algorithm-profiles/{profile_id}` | Update a local parameter profile |
| `DELETE` | `/api/v1/algorithm-profiles/{profile_id}` | Delete a local parameter profile |
| `GET` | `/api/v1/benchmarks` | List built-in and provider-backed benchmark functions |\n| `GET` | `/api/v1/benchmarks/suites` | Report suite availability at a requested dimension |\n| `GET` | `/api/v1/plugins` | Report algorithm and benchmark plugin diagnostics |
| `POST` | `/api/v1/experiments/run` | Run a synchronous experiment from scripts |
| `POST` | `/api/v1/experiments/jobs` | Start a background experiment job |
| `GET` | `/api/v1/experiments/jobs/{job_id}` | Poll status and live NFE progress |
| `GET` | `/api/v1/experiments/jobs/{job_id}/files/{filename}` | Download completed experiment outputs |
| `POST` | `/api/v1/benchmarks/{name}/evaluate` | Evaluate a point on a benchmark |
| `POST` | `/api/v1/statistics/wilcoxon` | Run the paired Wilcoxon helper |
| `POST` | `/api/v1/statistics/friedman` | Run the Friedman helper |
| `POST` | `/api/v1/statistics/holm` | Apply Holm p-value adjustment |
| `POST` | `/api/v1/experiments/ablation` | Start a controlled four-variant PSO component-ablation job |
| `POST` | `/api/v1/research/studies` | Run sensitivity, tuning, interaction, ablation or robustness study |
| `GET` | `/api/v1/research/studies/{study_id}` | Inspect completed study or checkpoint status |
| `POST` | `/api/v1/research/studies/{study_id}/resume` | Resume a checkpointed study with the saved configuration |
| `GET` | `/api/v1/analytics/jobs/{job_id}` | Generate aligned curves, ranks, paired tests and analysis artifacts for a completed job |
| `GET` | `/api/v1/engineering/problems` | List built-in and saved custom engineering models |
| `GET` | `/api/v1/engineering/problems/{problem_id}` | Inspect variables, objectives, constraints and references |
| `GET` | `/api/v1/engineering/plugins` | Inspect engineering entry-point plugin diagnostics |
| `POST` | `/api/v1/engineering/solve` | Run constrained single-objective engineering search |
| `POST` | `/api/v1/engineering/multiobjective/run` | Run NSGA-II Pareto search |
| `POST` | `/api/v1/optimization/multiobjective/run` | Unified NSGA-II execution route (legacy engineering route remains available) |
| `POST` | `/api/v1/optimization/multiobjective/metrics` | Calculate Pareto quality indicators from an explicit approximation/reference set |
| `GET` / `POST` | `/api/v1/engineering/custom-problems` | List or save safe expression-based custom models |

Interactive request schemas are available through the FastAPI OpenAPI page at `/docs`.

---

## Scientific workflow

The long-term workflow is designed around a traceable chain from a research question to an auditable result.

```mermaid
flowchart LR
    H["Research hypothesis"] --> P["Pre-registered protocol"]
    P --> A["Algorithm & version"]
    P --> B["Benchmark / problem"]
    A --> E["Controlled experiments"]
    B --> E
    E --> R["Immutable raw run data"]
    R --> D["Diagnostics & statistical analysis"]
    D --> F["Figures, tables & report"]
    F --> C["Reproducibility package"]
```

### Experimental protocol

For a defensible comparison, record at least:

- Research question and hypothesis
- Algorithm name, implementation version, and source reference
- Benchmark provider, version, function ID, dimension, bounds, and data provenance
- Population size and all algorithm parameters
- Maximum NFE and termination criteria
- Constraint-handling method and feasibility tolerance
- Number of independent runs and the complete seed list
- Per-run best fitness, best solution, runtime, and NFE
- Convergence traces and feasibility diagnostics
- Python, dependency, operating-system, and hardware information
- Analysis method, statistical corrections, and effect sizes

Use the same evaluation budget and compatible experimental conditions when comparing methods. Report runtime as well as NFE: equal NFE does not imply equal computational cost.

### Statistical design matters

- Use paired tests only when observations are meaningfully paired by the experimental design.
- Use Friedman-style blocked comparisons when algorithms are evaluated on the same benchmark blocks.
- Apply multiple-comparison correction when conducting a family of pairwise tests.
- Report effect sizes and descriptive distributions, not p-values alone.
- State how ties, failed runs, infeasible solutions, and missing observations are handled.
- Avoid treating repeated runs on a single function as a substitute for testing across diverse problems.

The platform should help make these decisions explicit; it must not automatically turn an invalid comparison into a scientific conclusion.

---

## Benchmark and CEC policy

CEC suites are particularly sensitive to implementation details. A valid integration must preserve the official function identities and data mapping.

Before a CEC provider is labelled **validated**, its integration must be checked for:

1. Official function IDs, including deleted or skipped IDs
2. Shift-vector mapping
3. Rotation-matrix mapping
4. Shuffle/permutation data where applicable
5. Bias values and optimum conventions
6. Search bounds and supported dimensions
7. Data-file integrity and expected file layout
8. Reference outputs from an authoritative implementation
9. Provider version, license, and redistribution conditions

A successful import, finite function value, or metadata inspection is only a smoke test. It is not numerical certification.

CEC source code and data must not be redistributed unless the applicable terms permit it. When redistribution is not permitted, document a user-managed installation workflow and record the provider/version used in each experiment.

MORP v0.13.0 exposes the 11 CEC years listed by the optional OPFUNU-core provider (2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022). Install it with `pip install -e ".[cec]"` and run `morp-cec-audit`. This is year-level provider integration; it does not imply that every CEC track, function ID, dimension or technical-report revision is present or independently certified.

---

## Engineering optimization policy

Engineering cases must be treated as constrained mathematical models, not merely as objective functions with guessed penalties.

Each executable problem should document:

- Decision variables, units, and bounds
- Objective equation and optimization direction
- Equality and inequality constraints
- Constraint scaling and feasibility tolerances
- Violation aggregation and constraint-handling strategy
- Reference solution and the conditions under which it was reported
- Original paper or authoritative source
- Independent numerical tests

The current engineering registry contains 13 executable formulations, including pressure-vessel, spring, welded-beam, truss, cantilever, speed-reducer, gear-train, tubular-column, I-beam, clutch-brake, piston-lever and two economic-load-dispatch variants. The Welded Beam model exposes fabrication cost and tip deflection for NSGA-II; custom safe-expression models can declare multiple objectives. The catalog is not exhaustive and does not yet include full AC/DC OPF, TEMA heat-exchanger rating, chemical-process synthesis or finite-element models.

Implementation status is not the same as independent validation. Pressure Vessel and Welded Beam include reference-scale regression points; the other formulations still need independent comparison against authoritative implementations and published optimum tables. No engineering model should be described as fully validated until that work is complete.

---

## Roadmap after v1.0.0

The v0.21–v0.26 integration roadmap has been consolidated into v1.0.0 where the underlying capabilities were already implemented in v0.20.0. Future work is now focused on extending validated coverage rather than duplicating existing modules.

| Priority | Focus | Intended next work |
|---|---|---|
| 1 | Multiobjective methods | Add and independently test further solvers such as NSGA-III and MOEA/D; add benchmark families with traceable reference fronts |
| 2 | Benchmark coverage | Add licensed, track-aware multiobjective/discrete CEC adapters only where official data and provider contracts are available and validated |
| 3 | Mixed/combinatorial search | Develop domain-appropriate integer, categorical, permutation and combinatorial operators rather than relying only on repair after continuous variation |
| 4 | Engineering breadth | Add AC/DC OPF, full heat-exchanger/TEMA, process and finite-element models with authoritative equations and independent reference checks |
| 5 | Scientific reporting | Add journal-oriented figure/table exports and further robust multi-comparison methods with clearly documented assumptions |
| 6 | Product quality | Complete full-page localization, browser E2E, external CI, dependency audits and release attestation in configured environments |

### Planned algorithm families

The registry is intended to accommodate evolutionary, swarm-intelligence, physics-inspired, human/social-inspired, trajectory-based, hybrid, and multi-objective methods.

Potential candidates include GA, DE, SHADE/L-SHADE, CMA-ES, PSO, GWO, WOA, HHO, ABC, ACO, SA, Tabu Search, NSGA-II, NSGA-III, MOEA/D, and carefully justified hybrid methods.

**Names in this roadmap are candidates, not a statement that their implementations are currently included.** Each addition requires an original reference, license review, equation-level implementation notes, tests, and reproducible validation.

---

## Development and quality checks

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the Python test suite:

```bash
python -m pytest
```

Run lint checks:

```bash
ruff check src tests scripts
```

Run the built-in release implementation-contract audit:

```bash
morp-audit --dimension 5 --max-evals 64 --seed 2026 --output-dir artifacts/release-audit
```

Build and validate a deterministic release archive:

```bash
morp-engineering-audit --output-dir artifacts/engineering-audit

python scripts/package_release.py --project-root . --output artifacts/MORP_v1.0.0_Release.zip
```

Build the frontend:

```bash
cd apps/web
npm install
npm run build
```

The GitHub Actions workflow is configured for Python 3.10–3.13 on Linux, Windows and macOS, a three-platform Node.js 20 production build, Python `pip-audit`, npm `npm audit`, and a release-artifact job gated on the preceding jobs.

A passing CI run demonstrates that the configured software checks pass. It does **not** certify scientific correctness of every algorithm, benchmark, or engineering model.

---

## Configure the project identity

The repository is preconfigured for the initial public home of MORP:

- Project: `MORP`
- GitHub repository: [`sia9r/MORP`](https://github.com/sia9r/MORP)
- GitHub Pages: <https://sia9r.github.io/MORP/>
- Current maintainer handle: `@sia9r`

If the repository owner, project name, or preferred publication author name changes later, update the identity from the repository root:

```bash
python scripts/update_identity.py \
  --name "MORP" \
  --author "Your preferred publication name" \
  --github-username "sia9r"
```

Use your preferred scholarly author name in `--author` before creating a citable release. A GitHub handle is a convenient initial maintainer identifier, but it does not have to be the name used in academic publications.

Review all changes before committing:

```bash
git diff
```

## GitHub Pages

A workflow is provided to deploy the static content in `docs-site/` through GitHub Pages.

To enable it:

1. Push the repository to GitHub.
2. Open **Settings → Pages**.
3. Set the build and deployment source to **GitHub Actions**.
4. Push a change to `main` or `master`, or run the workflow manually.

The current Pages content is a simple project landing page. It is not yet the full technical documentation site.

---

## Citation

If you use this software, please cite the exact version used in your work. GitHub can read the repository's [`CITATION.cff`](CITATION.cff) file and display citation information.

For archival releases, connect the GitHub repository to Zenodo and archive a tagged release to obtain a version-specific DOI. Do not cite a placeholder DOI or an unarchived development snapshot as though it had a permanent DOI.

When publishing research:

1. Cite this software and the exact release/commit used.
2. Cite the original papers for the algorithms being compared.
3. Cite the authoritative benchmark-suite papers and data providers.
4. Cite the original sources for engineering formulations.
5. Describe any implementation deviations and experimental settings.

See [`CITATION.cff`](CITATION.cff).

---

## Contributing

Contributions are welcome, especially those that improve scientific reliability, test coverage, documentation, and reproducibility.

Before proposing a new algorithm, benchmark, or engineering problem:

- Identify the original publication and authoritative source.
- Check source-code and dataset licenses.
- Preserve the original method separately from modified variants.
- Document equations, parameters, boundary handling, and implementation deviations.
- Add deterministic unit tests and suitable numerical validation.
- Include a reproducible experiment protocol where relevant.

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request.

## License

The project is distributed under the **Apache License 2.0**. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

Third-party algorithms, source code, benchmark datasets, and reference implementations may have separate licenses and attribution requirements. The project license does not override those terms.

## Security

Do not publish access tokens, credentials, private datasets, or security-sensitive information in issues or pull requests. See [`SECURITY.md`](SECURITY.md).

---

<div align="center">

**From algorithm ideas to reproducible scientific evidence.**

Built for transparent experimentation, careful validation, and extensible optimization research.

<sub>© 2026 sia9r · Apache-2.0 · Early development</sub>

</div>


## Provenance and ownership verification

New experiment folders automatically contain `provenance.json`, including file-level SHA-256 digests and a Merkle root. Verify an experiment folder with:

```bash
morp-provenance verify path/to/experiment
```

Create a source snapshot with `morp-provenance create . --type source_release`. Optional Ed25519 signing is available with `python -m pip install -e ".[signing]"`; keep private keys offline and verify against a public key obtained independently. A hash manifest detects changes but does not alone authenticate its publisher.
