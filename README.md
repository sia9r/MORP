 <div align="center">
  <img src="assets/readme-hero.svg" alt="MORP — Metaheuristic Optimization Research Platform" width="100%">
</div>
<p align="center">
  <strong>Language:</strong> English · <a href="README.fa.md">فارسی</a>
</p>
<h1 align="center">MORP</h1>
<h3 align="center">Metaheuristic Optimization Research Platform</h3>
<p align="center">
  <strong>Design algorithms. Build experiments. Inspect search behavior. Evaluate evidence. Reproduce results.</strong>
</p>
<p align="center">
  <a href="https://github.com/sia9r/MORP/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/sia9r/MORP/actions/workflows/ci.yml/badge.svg">
  </a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="License Apache 2.0" src="https://img.shields.io/badge/License-Apache--2.0-2ea44f.svg">
  <img alt="Interface Local Web App" src="https://img.shields.io/badge/Interface-Local%20Web%20App-7c3aed">
  <img alt="Research Software" src="https://img.shields.io/badge/Focus-Reproducible%20Research-0f766e">
  <img alt="Development status" src="https://img.shields.io/badge/Status-Early%20Development-orange">
</p>
<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#current-capabilities">Capabilities</a> ·
  <a href="#scientific-workflow">Scientific Workflow</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#citation">Citation</a>
</p>

The Idea
Metaheuristic research is rarely just about implementing an optimizer.
A defensible optimization study also requires trustworthy benchmark definitions, controlled evaluation budgets, independent runs, transparent constraint handling, convergence diagnostics, statistical comparisons, ablation experiments, and traceable results.
MORP (Metaheuristic Optimization Research Platform) is an open-source project designed to bring these activities together in one extensible, local-first research environment.
The long-term objective is to provide researchers and developers with a unified workspace for:
Computational intelligence and metaheuristic optimization.
Evolutionary computation and swarm intelligence.
Continuous, discrete, constrained, and multi-objective optimization.
Benchmark-suite evaluation, including CEC competitions.
Mechanical, structural, electrical, energy, and process optimization.
Algorithm design, hybridization, ablation, and parameter studies.
Reproducible computational experiments and scientific reporting.
Research principle: A feature is not scientifically validated merely because it runs. Its formulation, implementation, provenance, evaluation protocol, and limitations must be documented and tested.

Project Status — Read Before Using Results
MORP is currently an early development scaffold (v0.1.0), not yet a complete optimization platform.
The current release establishes the initial software architecture and a small executable path through the scientific core and local web interface. The roadmap below describes intended work, not functionality that is already available.
AreaAvailable in v0.1.0Not yet deliveredScientific coreContinuous problem abstraction, bounds metadata, result modelGeneral mixed-variable and multi-objective problem systemAlgorithmsRandom Search for pipeline smoke testsResearch-grade collection of competitive metaheuristicsClassical benchmarksSphere, Rosenbrock, Rastrigin, Ackley, GriewankExpanded and independently cross-checked catalogCEC suitesAdapter/documentation scaffold onlyIntegrated, numerically validated CEC providersEngineeringProblem interface and planned-problem catalogExecutable, equation-verified engineering casesExperimentsSingle-run wrapper; seed and NFE recorded by the current optimizer resultBatch orchestration, database-backed history, immutable run archiveStatisticsPaired Wilcoxon, Friedman, Holm adjustment helpersFull statistical workflow and broader post-hoc analysisInterfaceInitial local web-interface scaffoldComplete researcher-oriented interactive application
Important: Results from the initial scaffold must not be interpreted as a comprehensive scientific validation of MORP or as evidence that its planned algorithms and benchmark providers are already implemented.

Table of Contents
The Idea
Project Status
Scientific Workflow
Algorithm Research
Benchmark Laboratory
CEC Benchmark Suites
Engineering Optimization
Experiment Management
Statistical Analysis
Ablation Studies
Convergence and Diversity Analysis
Reproducibility
Architecture
Local Web Interface
Quick Start
Roadmap
Contributing
License
Citation

Scientific Workflow
MORP is being designed around the complete experimental lifecycle of computational optimization research.
flowchart TD
    A["Research Question"] --> B["Algorithm Selection"]
    B --> C["Benchmark Selection"]
    C --> D["Experimental Configuration"]
    D --> E["Independent Runs"]
    E --> F["Raw Data Collection"]
    F --> G["Convergence and Diversity Analysis"]
    G --> H["Statistical Evaluation"]
    H --> I["Ablation and Sensitivity Studies"]
    I --> J["Scientific Reports"]
    J --> K["Reproducible Research Archive"]
The intended workflow includes:
Selecting one or multiple optimization algorithms.
Selecting benchmark functions or engineering problems.
Configuring population size, dimensionality, bounds, evaluation budgets, and random seeds.
Executing independent experimental runs.
Recording objective evaluations and convergence histories.
Comparing algorithms under equivalent computational budgets.
Performing statistical tests and effect-size analysis.
Investigating algorithm components through ablation studies.
Exporting results for scientific reporting.

Algorithm Research
MORP is not intended to focus on one particular optimizer.
The goal is to support a broad and extensible collection of optimization algorithms from different research families.
Potential algorithm families include:
FamilyExamplesEvolutionary algorithmsGA, DE, SHADE, L-SHADE, CMA-ESSwarm intelligencePSO, GWO, WOA, ABC, ACOPhysics-basedGSA, EO, MVOHuman-inspiredVarious human-based optimization algorithmsNature-inspiredHHO, SCA, MPA and othersHybrid methodsDE-PSO, adaptive hybrids, memetic algorithmsLocal searchHill Climbing, Simulated Annealing, neighborhood searchAdvanced adaptive methodsReinforcement learning, adaptive operators, memory-based search
These are examples of the intended algorithm catalog, not a declaration that all implementations are currently available.
Algorithm implementation requirements
Every research-grade implementation should document:
Original publication and bibliographic reference.
Mathematical formulation.
Parameter definitions and recommended ranges.
Initialization procedure.
Exploration and exploitation mechanisms.
Boundary-handling strategy.
Termination criteria.
Computational complexity.
Function evaluation accounting.
Random-number generation and seed handling.
Implementation provenance and applicable license.
Where possible, original implementations should be preserved separately from modified or hybrid variants.

Benchmark Laboratory
A reliable benchmark environment is fundamental to meaningful optimization comparisons.
MORP aims to support several benchmark categories.
Classical benchmark functions
Examples include:
Sphere
Schwefel
Rosenbrock
Rastrigin
Ackley
Griewank
Zakharov
Levy
Michalewicz
Weierstrass
Bent Cigar
Discus
Different multimodal and unimodal functions
Each benchmark should provide, where applicable:
Mathematical definition.
Search-space dimensionality.
Lower and upper bounds.
Known global optimum.
Reference optimum value.
Separability information.
Unimodal or multimodal classification.
Shift and rotation information.
Mathematical and graphical representations.
Function Explorer
The planned interactive Function Explorer will allow users to:
Select individual functions.
Select multiple functions.
Select all functions in a benchmark collection.
Inspect mathematical equations.
View textual definitions and parameter information.
Display two-dimensional plots.
Explore three-dimensional surfaces.
Inspect contours and optimization landscapes.
Compare different functions interactively.

CEC Benchmark Suites
CEC competitions provide important standardized evaluation environments for evolutionary computation and continuous optimization.
MORP aims to support relevant CEC benchmark collections, including:
CEC 2005
CEC 2014
CEC 2017
CEC 2019
CEC 2020
CEC 2021
CEC 2022
Other relevant editions where reliable implementations are available.
CEC integration principles
CEC benchmark implementations must not be casually rewritten or approximated.
Each integrated suite should preserve and document:
Official function definitions.
Shift vectors.
Rotation matrices.
Shuffle data.
Function-specific biases.
Supported dimensions.
Official search-space bounds.
Evaluation conventions.
Reference implementations and provenance.
The platform should provide a benchmark-selection interface that supports:
Selecting a CEC edition.
Selecting individual functions.
Selecting multiple functions.
Selecting all available functions.
Choosing supported dimensions.
Configuring independent runs.
Reviewing benchmark metadata.
Numerical validation is mandatory before a CEC provider is considered research-ready.
An adapter that loads successfully is not sufficient evidence of a correct implementation.

Engineering Optimization
MORP also aims to provide a collection of constrained engineering optimization problems.
Potential benchmark problems include:
ProblemOptimization domainThree-Bar TrussStructural optimizationPressure VesselMechanical designTension-Compression SpringMechanical engineeringWelded BeamStructural and mechanical designSpeed ReducerMechanical designRolling BearingMechanical designOther structural problemsCivil and structural engineering
Additional application domains may include:
UAV path planning.
Energy systems.
Power-system optimization.
Process engineering.
Scheduling and resource allocation.
Real-world constrained optimization.
Engineering problem requirements
Every engineering problem should include:
Original mathematical formulation.
Decision variables and their bounds.
Objective function.
Equality constraints.
Inequality constraints.
Feasibility tolerances.
Constraint-handling strategy.
Known reference solutions.
Source publication and provenance.
Different constraint-handling methods should be configurable where scientifically appropriate.
Potential methods include:
Static penalty functions.
Dynamic penalty functions.
Adaptive penalties.
Feasibility-first selection.
Repair operators.
Constraint-preserving representations.
Engineering results must be checked against the original problem formulation and trusted reference solutions.

Experiment Management
A research platform should make experimental design straightforward and transparent.
The planned Experiment Studio will support:
Multiple algorithms per experiment.
Multiple benchmark functions.
Batch execution.
Configurable population sizes.
Configurable dimensionalities.
Independent random seeds.
Iteration and NFE budgets.
Execution-time recording.
Repeated experiments.
Experiment configuration export.
Raw-result storage.
Experiment comparison.
Recommended experimental outputs
Each experiment should preserve:
experiment/
│
├── config/
│   └── experiment_config.json
│
├── raw/
│   ├── runs.csv
│   ├── convergence.csv
│   └── evaluations.csv
│
├── statistics/
│   ├── summary.csv
│   ├── statistical_tests.csv
│   └── rankings.csv
│
├── plots/
│   ├── convergence/
│   ├── boxplots/
│   ├── diversity/
│   └── comparisons/
│
└── reports/
    ├── experiment_report.pdf
    └── experiment_summary.xlsx
This is the intended experiment archive structure, not a claim that every directory and export is implemented in v0.1.0.

Statistical Analysis
Optimization algorithms are stochastic. A single successful run is not sufficient evidence of superiority.
MORP aims to provide a comprehensive statistical analysis environment.
Descriptive statistics
Best
Worst
Mean
Median
Standard deviation
Variance
Interquartile range
Success rate
Mean execution time
Function evaluations
Statistical tests
TestIntended applicationWilcoxon signed-rankPaired comparison of two algorithmsFriedman testComparison of multiple algorithms across problemsHolm adjustmentMultiple-comparison correctionMann–Whitney UIndependent-sample comparison where appropriateKruskal–WallisComparison of multiple independent groups where appropriate
Additional statistical reporting
The planned analysis environment should also support:
Average ranking.
Critical difference diagrams where appropriate.
Effect-size measures.
Confidence intervals.
Multiple-comparison analysis.
Statistical significance reporting.
Statistical tests must be selected according to the experimental design and assumptions. A small p-value alone should not be treated as proof of practical superiority.

Ablation Studies
Ablation studies are essential when developing improved or hybrid metaheuristic algorithms.
MORP aims to make component-level evaluation straightforward.
For example, consider an algorithm containing:
Adaptive initialization.
Differential mutation.
Lévy-flight exploration.
Local search.
An ablation experiment could compare:
VariantComponentsFull algorithmAll components enabledVariant AWithout adaptive initializationVariant BWithout differential mutationVariant CWithout Lévy flightVariant DWithout local searchBaselineOriginal algorithm
Each variant should be evaluated using comparable:
Benchmark functions.
Dimensions.
Population sizes.
Function evaluation budgets.
Random seeds.
Independent runs.
Ablation output
Each component should have its own results directory containing:
Configuration.
Raw experimental results.
Convergence histories.
Statistical summaries.
Comparison plots.
Performance differences relative to the complete algorithm.
The purpose is to identify which components contribute to performance, robustness, diversity, and convergence.

Convergence and Diversity Analysis
Final fitness values alone cannot explain how an optimizer searches.
MORP aims to support deeper analysis of population behavior.
Potential diagnostics include:
Best-so-far convergence.
Median convergence.
Mean convergence.
Population diversity.
Diversity decay.
Exploration and exploitation behavior.
Premature convergence detection.
Parameter trajectories.
Operator success rates.
Population distribution.
Search-space coverage.
These diagnostics are particularly important when evaluating improved algorithms and hybrid mechanisms.

Reproducibility
Reproducibility is a core design principle of MORP.
A scientifically useful experiment should preserve enough information for another researcher to understand and reproduce its execution.
The intended reproducibility model includes:
Explicit random seeds.
Algorithm configuration.
Benchmark identification.
Function dimensionality.
Search-space bounds.
Function evaluation budgets.
Independent-run identifiers.
Software and dependency versions.
Execution environment information.
Raw numerical results.
Convergence histories.
Experiment timestamps.
Source-code revision identifiers.
Results should not be silently overwritten.
Experiment configurations and raw outputs should remain traceable to their corresponding algorithm implementations and benchmark definitions.

Architecture
MORP is intended to follow a modular, extensible architecture.
The conceptual architecture separates the following responsibilities:
ModuleResponsibilityCoreOptimization abstractions and shared data modelsAlgorithmsIndependent optimizer implementationsBenchmarksClassical and standardized benchmark functionsEngineeringConstrained engineering problemsExperimentsExperiment configuration and executionStatisticsStatistical tests and result analysisVisualizationScientific plots and interactive visualizationsResultsRaw data and experiment archivesInterfaceLocal web-based research environmentDocumentationMathematical and implementation documentation
The architecture should allow new algorithms, benchmarks, and engineering problems to be introduced without modifying unrelated components.

Local Web Interface
MORP is intended to provide a local-first web application.
The application should run locally and be accessible through a web browser rather than requiring users to install a traditional desktop application.
The planned interface includes:
Research Dashboard
Project overview.
Recent experiments.
Algorithm catalog.
Benchmark catalog.
Experiment status.
Result summaries.
Algorithm Laboratory
Algorithm selection.
Mathematical documentation.
Parameter configuration.
Original and modified algorithm comparison.
Hybrid algorithm configuration.
Function Explorer
Classical benchmark catalog.
CEC benchmark selection.
Mathematical equations.
Interactive two-dimensional and three-dimensional visualizations.
Function metadata.
Experiment Studio
Multiple algorithm selection.
Multiple benchmark selection.
Batch execution.
Random seed management.
Evaluation-budget configuration.
Progress monitoring.
Statistical Laboratory
Statistical comparisons.
Convergence analysis.
Ablation studies.
Parameter sensitivity.
Population diversity.
Publication-quality figures.
Research Reports
CSV exports.
Excel workbooks.
PDF reports.
Scientific tables.
Reproducibility metadata.
These are planned application capabilities. The initial local interface is only a development scaffold.

Quick Start
Requirements
RequirementVersionPython3.10 or higherGitRecommendedOperating systemWindows, Linux, macOSInterfaceModern web browser
1. Clone the repository
git clone https://github.com/sia9r/MORP.git
cd MORP
2. Create a virtual environment
python -m venv .venv
Activate it on Windows PowerShell:
.venv\Scripts\Activate.ps1
On Linux or macOS:
source .venv/bin/activate
3. Upgrade pip
python -m pip install --upgrade pip
4. Install MORP
python -m pip install -e ".[cec]"
5. Verify dependencies
python -m pip check
The CEC extra provides the optional benchmark-related dependencies declared by the project. Its installation does not imply that every CEC suite is already numerically validated or ready for scientific use.
Note: A stable one-command launcher for the complete research application will be documented when the application entry point is finalized.

Roadmap
MORP will be developed incrementally, prioritizing scientific correctness and extensibility.
Phase 1 — Foundation
Initial repository.
Initial scientific-core scaffold.
Basic benchmark abstractions.
Initial local web-interface scaffold.
Initial documentation.
Comprehensive test coverage.
Stable application entry point.
Phase 2 — Scientific Core
General optimization problem model.
Standardized algorithm interface.
Reliable random-number management.
Consistent NFE accounting.
Boundary-handling framework.
Constraint-handling framework.
Benchmark validation framework.
Phase 3 — Algorithm Library
Classical evolutionary algorithms.
Swarm intelligence algorithms.
Modern metaheuristics.
Adaptive optimization methods.
Hybrid optimization methods.
Algorithm documentation and provenance.
Phase 4 — Benchmark Laboratory
Expanded classical benchmark collection.
CEC benchmark providers.
Benchmark metadata validation.
Engineering optimization catalog.
Numerical verification of benchmark implementations.
Phase 5 — Experiment Studio
Batch experiment execution.
Multiple algorithm comparison.
Multiple benchmark selection.
Experiment history.
Raw result archives.
Reproducibility metadata.
Phase 6 — Advanced Research Tools
Ablation studies.
Parameter sensitivity analysis.
Wilcoxon and Friedman workflows.
Post-hoc statistical analysis.
Diversity diagnostics.
Advanced convergence analysis.
Effect-size reporting.
Phase 7 — Professional Research Interface
Complete interactive dashboard.
Algorithm explorer.
Function explorer.
Interactive three-dimensional visualizations.
Experiment monitoring.
Statistical laboratory.
Scientific report generation.
Phase 8 — Research Ecosystem
Versioned experiment archives.
Publication-ready exports.
Citation metadata.
Extensive documentation.
Community contributions.
Stable public release.

Contributing
Contributions from researchers, developers, and optimization enthusiasts are welcome.
Potential contribution areas include:
New optimization algorithms.
Benchmark implementations.
Mathematical verification.
Engineering optimization problems.
Statistical methods.
Visualization tools.
Testing and validation.
Documentation and tutorials.
Contribution principles
All contributions should prioritize:
Scientific correctness.
Mathematical transparency.
Reproducibility.
Clear implementation provenance.
Appropriate testing.
License compatibility.
Accurate documentation.
For algorithm contributions, please include the original research reference and clearly distinguish the original method from any modifications.
Suggested contribution workflow
Fork the repository.
Create a feature branch.
Implement and test the contribution.
Document mathematical and implementation details.
Submit a pull request.

License
MORP is distributed under the Apache License 2.0.
See the LICENSE file for the full license text.
The Apache 2.0 license permits use, modification, and redistribution subject to its terms.
Academic citation request: If MORP contributes to a research publication, please cite the repository and the specific version used.
Academic citation is requested to support attribution and traceability. The Apache 2.0 license itself does not impose a general academic citation requirement.

Citation
If you use MORP in academic research, please cite the repository and the exact release or commit used.
A suggested BibTeX entry is:
@software{morp,
  title  = {MORP: Metaheuristic Optimization Research Platform},
  author = {project_author},
  year   = {2026},
  url    = {https://github.com/sia9r/MORP},
  version = {0.1.0}
}
Replace project_author with the final author or maintainer attribution when it is established.
A DOI and formal archival citation can be added when a suitable release is published.

Acknowledgements
MORP is intended to build upon the broader open-source scientific computing and optimization ecosystem.
We acknowledge the researchers, developers, and institutions whose published work, benchmark suites, and open-source implementations make reproducible optimization research possible.
All third-party algorithms and benchmark resources integrated into MORP should retain their original attribution and comply with their respective licenses.

<div align="center">
MORP — From Algorithm Ideas to Reproducible Scientific Evidence.
An open research platform for computational optimization.
GitHub Repository · Issues · Discussions
</div>
