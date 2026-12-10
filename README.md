<!-- SPDX-FileCopyrightText: 2026 sia9r -->
<!-- SPDX-License-Identifier: Apache-2.0 -->
<!-- MORP-Project: MORP -->

<div align="center">
  <img src="assets/readme-hero.svg" alt="MORP — Metaheuristic Optimization & Research Platform" width="100%">
</div>

<p align="center"><strong>English · <a href="README.fa.md">فارسی</a></strong></p>

<h1 align="center">MORP 1.1.0</h1>
<h3 align="center">Metaheuristic Optimization & Research Platform</h3>

<p align="center"><strong>Explore algorithms · Compose operators · Build research projects · Run reproducible experiments · Inspect evidence</strong></p>

<p align="center">
  <a href="https://github.com/sia9r/MORP/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/sia9r/MORP/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Node 20+" src="https://img.shields.io/badge/Node.js-20%2B-339933?logo=node.js&logoColor=white">
  <img alt="Apache 2.0" src="https://img.shields.io/badge/License-Apache--2.0-2ea44f.svg">
  <img alt="Local research workspace" src="https://img.shields.io/badge/Deployment-Local%20Workspace-7c3aed">
</p>

---

## What is MORP?

MORP is a local research environment for continuous optimization and metaheuristic algorithm development. It combines an executable optimizer registry, classical benchmark functions, engineering-design formulations, experiment orchestration, statistical analysis, provenance records, and a web workspace.

**MORP 1.1.0 expands the platform in three directions:**

1. **A larger first-party optimizer library:** 16 registered built-in algorithms, including eight new implementations in this release.
2. **Algorithm Studio:** create and version algorithm projects, import Python/MATLAB source, compose reusable operators, generate an editable optimizer skeleton, and export a project archive.
3. **MATLAB-to-Python conversion tools:** convert a documented MATLAB syntax subset, inspect unsupported statements, and compare paired MATLAB/Python reference outputs.

The platform also retains the existing experiment planner, benchmark explorer, engineering optimization, Research Lab, ablation studies, statistical analysis, reporting, plugin manager, and one-click launchers.

## Quick start

### End users

1. Download and extract the MORP source archive.
2. Ensure Python 3.10+ and Node.js 20+ are available. The current launcher checks for Python; the web dependencies are installed by the launcher on first run where network access is available.
3. Start MORP:
   - Windows: double-click `morp-start-windows.bat` (also available as `Start MORP.bat`).
   - macOS: double-click `morp-start-macos.command` (also available as `Start MORP.command`).
   - Linux: run `./morp-start-linux.sh` (also available as `./start_morp.sh`).
4. Approve optional third-party provider installation only after reviewing its license and source.
5. The launcher starts the local API and web application and opens the browser when the services are ready.

Default local addresses:

- Web workspace: `http://127.0.0.1:5173`
- API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/v1/health`

Stop MORP with `Ctrl+C` in the launcher terminal or run the matching `morp-stop-*.bat`, `.command`, or `.sh` script. Stop scripts only target process groups recorded by the MORP launcher. The launchers are convenience scripts, not native signed installers; Python and Node.js are still prerequisites in this release.

### Developers

```bash
# Python backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev]"

# Web frontend
cd apps/web
npm install
npm run build
npm run dev
```

In another terminal, from the repository root:

```bash
python -m metaheuristic_lab
```

If `npm install` fails, inspect the npm error and verify the Node version, network access, antivirus file locking, and whether the project is inside a cloud-synced folder. This source snapshot does not currently ship a package-lock.json.

## Built-in algorithms

MORP 1.1.0 registers the following first-party implementations for continuous, bounded, single-objective minimization:

| ID | Algorithm | Family / core mechanism |
|---|---|---|
| RandomSearch | Random Search | Uniform sampling baseline |
| PSO | Particle Swarm Optimization | Global-best particle swarm |
| DE | Differential Evolution | DE/rand/1/bin |
| GWO | Grey Wolf Optimizer | Alpha/beta/delta leadership |
| WOA | Whale Optimization Algorithm | Encircling, random search and spiral movement |
| ABC | Artificial Bee Colony | Employed, onlooker and scout phases |
| GA | Real-coded Genetic Algorithm | Tournament selection, BLX-alpha and Gaussian mutation |
| SA | Simulated Annealing | Gaussian proposals and geometric cooling |
| FA | Firefly Algorithm | Distance-decaying attractiveness |
| BA | Bat Algorithm | Frequency, velocity, loudness and pulse rate |
| SCA | Sine Cosine Algorithm | Sine/cosine position updates |
| HS | Harmony Search | Harmony memory and pitch adjustment |
| CS | Cuckoo Search | Lévy-flight proposals and nest abandonment |
| MFO | Moth-Flame Optimizer | Spiral moth-to-flame movement |
| SSA | Salp Swarm Algorithm | Leader/follower chain update |
| ALO | Ant Lion Optimizer | Ant random walks guided by antlions and elite |

These are concrete implementations, not merely catalog entries. They share the MORP optimizer contract, seeded random-number generators, bounded search handling, and objective-evaluation accounting. Exact implementation choices and limitations are recorded in the algorithm metadata and source. A published method may have multiple variants; MORP's implementation should not be assumed to reproduce every variant described in the literature.

## Algorithm Studio

Open **Algorithm Studio** from the workspace sidebar.

### Algorithm projects

- Create a project with a name, description, and base algorithm.
- Edit Python source in the built-in editor.
- Import `.py` source or `.m` MATLAB files.
- Save immutable source snapshots (`1.0.0`, `1.0.1`, …).
- Record component choices as project metadata.
- Export a ZIP archive containing source, metadata, and version snapshots.
- Open a saved project folder in VS Code when the `vscode://` protocol is registered.

### Operator Composer

The shared operator library includes the following methods:

| Component | Available choices |
|---|---|
| Initialization | Uniform random, Latin hypercube, Sobol, Halton, opposition-based, logistic chaotic, good-point lattice, orthogonal-style two-level design, custom |
| Selection | Tournament, roulette wheel, rank, random, truncation, elitist, custom |
| Crossover | Uniform, arithmetic, simulated binary, BLX-alpha, differential, custom |
| Mutation | Gaussian, polynomial, uniform reset, differential perturbation, bit-flip, custom |
| Boundary handling | Clipping, reflection, random repair, periodic repair, resampling, custom |
| Diversity | Crowding distance, fitness sharing, niching, adaptive restart, none, custom |
| Parameter adaptation | Fixed, linear decay, nonlinear decay, self-adaptive, fuzzy, custom |
| Local search | None, coordinate search, Nelder–Mead, pattern search, custom |
| Constraint handling | Feasibility-first, static/adaptive penalty, death penalty, repair, custom |

The composer stores a design specification and can generate an editable starter optimizer using the selected initialization, selection, mutation and boundary-repair operators. A generated composition is a research starting point, not a validated novel method. Some listed operator names are extension points/design options rather than a claim that every possible operator has a complete production implementation. Incompatible combinations must be checked before a composed method is used.

### Custom source and execution safety

MORP currently stores imported user source and performs static Python syntax/contract inspection. The API does **not** import or execute arbitrary user code. This avoids silently executing untrusted `.py` files in the local server process. To run a custom implementation, review it and integrate it through the documented Python optimizer/plugin contract in a controlled development environment. A hardened per-platform sandbox and direct activation of user projects in the experiment registry remain future work.

## MATLAB to Python converter

The converter accepts pasted MATLAB source or a `.m` file. The current converter is deliberately conservative and supports a limited syntax subset, including simple function declarations, assignments, common scalar/vector math calls, and selected array literals/operators.

It does not currently translate arbitrary MATLAB programs, classes, nested functions, `parfor`, function handles, toolbox APIs, scripts with complex control flow, or every matrix/indexing semantic. Unsupported statements are listed by source line. Every conversion is marked `equivalence_status: not_verified` until paired test outputs are supplied.

### Numerical comparison

Use **Numerical equivalence check** to compare output arrays obtained independently from MATLAB and Python for identical test inputs. MORP reports sample count, matched count, maximum absolute error and maximum relative error using configurable tolerances. A passing test set is evidence only for those supplied cases; it is not a proof of equivalence for all possible inputs.

### Optional AI review

AI review is opt-in. Configure an OpenAI-compatible provider using environment variables before starting MORP:

```text
MORP_AI_API_KEY=...
MORP_AI_BASE_URL=https://api.openai.com/v1/chat/completions
MORP_AI_MODEL=gpt-4.1-mini
```

The user must click **Analyze source**. Only then is the source sent to the configured endpoint. Without a configured key, MORP provides static AST inspection and clearly reports that AI is unavailable. Do not submit confidential or licensed code to a third-party provider unless you have permission.

## Research projects, versions and ablation

Algorithm Studio maintains project source snapshots and component metadata. The existing Research Lab provides sensitivity, finite parameter tuning, interaction, ablation and seed-robustness study workflows with common-seed comparisons and archived results.

For a defensible ablation study:

1. Preserve an unchanged baseline implementation.
2. Create a version for each intervention and record the exact change.
3. Compare baseline and variants using the same benchmark, dimension, evaluation budget and paired seed schedule.
4. Run both component-addition and component-removal tests where appropriate.
5. Report raw results, effect sizes, confidence intervals and multiple-comparison handling.
6. Avoid attributing improvements to one component when several changes were introduced simultaneously.

**Current integration boundary:** Algorithm Studio version snapshots are not yet automatically wired into the experiment registry as executable algorithm variants. Use the existing registered optimizers and Research Lab for execution; custom source remains stored/reviewable but not directly run by the API.

## Benchmarks and CEC

The built-in classical benchmark catalog contains 17 executable functions. The optional OPFUNU-core adapter exposes compatible continuous scalar single-objective functions for documented CEC years 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022 when the external provider and dimension support them.

MORP does not claim that this adapter covers every CEC track. Multiobjective, constrained, discrete, and other specialized competition tracks require separate official definitions and adapters. Third-party provider code is not copied into MORP. Review the provider license and citation obligations before installation and publication.

## Existing research capabilities

- Reproducible algorithm × benchmark × dimension × seed experiment matrices.
- Exact NFE budgets and bounded worker execution.
- Live job status, result CSV/JSON artifacts, convergence and diversity traces.
- Benchmark and algorithm metadata registries, plugin discovery and local enable/disable policy.
- Engineering design problems with mixed variable types and explicit constraints.
- NSGA-II feasibility-first constrained multiobjective search.
- Wilcoxon signed-rank, Friedman, Holm adjustment, bootstrap intervals and paired effect sizes.
- Provenance manifests, SHA-256 integrity checks, optional Ed25519 signatures and ProofMark PDF reports.
- English/Persian workspace shell and RTL direction support.

## Data locations

- Source-controlled defaults: `configs/`.
- User algorithm projects: `user_data/algorithm_projects/`.
- Algorithm project versions: `user_data/algorithm_projects/<project-id>/versions/`.
- Experiment results: `results/`.
- Generated reports: under the corresponding experiment/report output directory.

Back up `user_data/` and `results/` before replacing a project folder or applying a patch. Do not store API keys in project metadata or commit them to Git.

## API highlights

- `GET /api/v1/algorithms`
- `GET /api/v1/algorithm-studio/operators`
- `GET /api/v1/algorithm-studio/projects`
- `POST /api/v1/algorithm-studio/projects`
- `POST /api/v1/algorithm-studio/projects/{id}/versions`
- `POST /api/v1/algorithm-studio/generate`
- `POST /api/v1/algorithm-studio/validate`
- `POST /api/v1/algorithm-studio/analyze`
- `POST /api/v1/converters/matlab-to-python`
- `POST /api/v1/converters/validate-equivalence`
- `POST /api/v1/research/studies`
- `POST /api/v1/experiments/run`

Interactive API documentation: `http://127.0.0.1:8000/docs`.

## Validation

Run the test suite from the repository root after installing the project in editable mode:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Build the frontend:

```bash
cd apps/web
npm install
npm run build
```

The release package should only be called fully validated after the Python suite, frontend production build, launcher smoke tests, API tests, and supported-platform checks pass. External CEC providers and AI endpoints need separate online integration tests.

## Scientific references and discovery sources

The following references are starting points for the algorithms implemented or catalogued by MORP. MORP's implementations are independently authored and should be checked against the exact method/variant in each paper before publication.

- Kennedy, J. & Eberhart, R. (1995). Particle Swarm Optimization. *Proceedings of ICNN*. DOI: [10.1109/ICNN.1995.488968](https://doi.org/10.1109/ICNN.1995.488968).
- Storn, R. & Price, K. (1997). Differential Evolution – A Simple and Efficient Heuristic for Global Optimization over Continuous Spaces. *Journal of Global Optimization*. DOI: [10.1023/A:1008202821328](https://doi.org/10.1023/A:1008202821328).
- Kirkpatrick, S., Gelatt, C. D. & Vecchi, M. P. (1983). Optimization by Simulated Annealing. *Science*. DOI: [10.1126/science.220.4598.671](https://doi.org/10.1126/science.220.4598.671).
- Mirjalili, S., Mirjalili, S. M. & Lewis, A. (2014). Grey Wolf Optimizer. *Advances in Engineering Software*. DOI: [10.1016/j.advengsoft.2013.12.007](https://doi.org/10.1016/j.advengsoft.2013.12.007).
- Mirjalili, S. & Lewis, A. (2016). The Whale Optimization Algorithm. *Advances in Engineering Software*. DOI: [10.1016/j.advengsoft.2016.01.008](https://doi.org/10.1016/j.advengsoft.2016.01.008).
- Karaboga, D. & Basturk, B. (2007). A powerful and efficient algorithm for numerical function optimization: artificial bee colony (ABC) algorithm. *Journal of Global Optimization*. DOI: [10.1007/s10898-007-9149-x](https://doi.org/10.1007/s10898-007-9149-x).
- Yang, X.-S. (2009). Firefly Algorithms for Multimodal Optimization. In *Stochastic Algorithms: Foundations and Applications*. DOI: [10.1007/978-3-642-04944-6_14](https://doi.org/10.1007/978-3-642-04944-6_14).
- Yang, X.-S. (2010). A New Metaheuristic Bat-Inspired Algorithm. In *Nature Inspired Cooperative Strategies for Optimization (NICSO 2010)*.
- Mahdavi, M., Fesanghary, M. & Damangir, E. (2007). An improved harmony search algorithm for solving optimization problems. *Applied Mathematics and Computation*. DOI: [10.1016/j.amc.2006.11.033](https://doi.org/10.1016/j.amc.2006.11.033).
- Yang, X.-S. & Deb, S. (2009). Cuckoo Search via Lévy Flights. *World Congress on Nature & Biologically Inspired Computing*.
- Mirjalili, S. (2015). Moth-flame optimization algorithm: A novel nature-inspired heuristic paradigm. *Knowledge-Based Systems*. DOI: [10.1016/j.knosys.2015.07.006](https://doi.org/10.1016/j.knosys.2015.07.006).
- Mirjalili, S. (2016). SCA: A Sine Cosine Algorithm for solving optimization problems. *Knowledge-Based Systems*. DOI: [10.1016/j.knosys.2015.12.022](https://doi.org/10.1016/j.knosys.2015.12.022).
- Mirjalili, S. et al. (2017). Salp Swarm Algorithm: A bio-inspired optimizer for engineering design problems. *Advances in Engineering Software*. DOI: [10.1016/j.advengsoft.2017.07.002](https://doi.org/10.1016/j.advengsoft.2017.07.002).
- Mirjalili, S. (2015). The ant lion optimizer. *Advances in Engineering Software*. DOI: [10.1016/j.advengsoft.2015.01.010](https://doi.org/10.1016/j.advengsoft.2015.01.010).
- Camacho Villalón et al. (2023). *Exposing the grey wolf, moth-flame, whale, firefly, bat, and antlion algorithms: six misleading optimization techniques inspired by bestial metaphors*. [Author manuscript](https://iridia.ulb.ac.be/~ccamacho/publications/ITOR-Exposing.pdf). This critical analysis is a reminder to evaluate algorithm mechanisms and experimental design, not just metaphorical novelty.
- Riza et al. (2026). `metaheuristicOpt` CRAN package documentation, used as an algorithm-discovery index (not as a source of copied implementation code). [CRAN PDF](https://cran.r-project.org/web/packages/metaheuristicOpt/metaheuristicOpt.pdf).

## License and attribution

MORP is distributed under Apache-2.0. See [`LICENSE`](LICENSE), [`NOTICE`](NOTICE), and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). Third-party providers retain their own licenses. Benchmark definitions, papers, datasets, and source packages may impose separate citation and redistribution obligations.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). New algorithms should include: original paper citation, precise variant description, parameter schema, deterministic seed handling, exact NFE accounting, bounds behavior, unit tests, and a note describing known limitations. Do not submit a metaphor-only algorithm without a clear search mechanism and meaningful comparison protocol.
