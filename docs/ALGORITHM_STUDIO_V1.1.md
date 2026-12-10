# Algorithm Studio — MORP 1.1.0

## Scope

Algorithm Studio provides a local project workspace for source authoring, import, static validation, version snapshots, operator-composition metadata, generated starter code, and ZIP export.

## Project storage

Projects are stored below `user_data/algorithm_projects/<project-id>/`:

```text
project-id/
├── project.json
├── algorithm.py
└── versions/
    ├── 1.0.0.py
    └── 1.0.1.py
```

Each save creates a new patch version and leaves previous source snapshots intact. Project metadata records the base algorithm, description, selected operator components, timestamps, current version, and version notes.

## Operator catalog

The API endpoint `GET /api/v1/algorithm-studio/operators` exposes initialization, selection, crossover, mutation, boundary handling, diversity, parameter adaptation, local search and constraint-handling choices.

`POST /api/v1/algorithm-studio/generate` creates an editable Python class skeleton using selected initialization, selection, mutation and boundary-repair choices. The generated method uses MORP's `OptimizationAlgorithm`, `ObjectiveEvaluator` and `OptimizationResult` contracts. It is an initial component-composed search method, not a validated new algorithm or a guarantee of synergy between operators.

The shared low-level implementations are in `metaheuristic_lab/operators.py`. Initialization methods include uniform random, Latin hypercube, Sobol, Halton, opposition-based, logistic chaotic, rank-1 lattice and a two-level orthogonal-style design. Selection, mutation and repair functions are documented in the source and tested for bounds/shape behavior.

## Source validation and execution policy

`POST /api/v1/algorithm-studio/validate` parses Python AST and reports classes with an `optimize` method. It does not import, execute, or certify user source. Imported Python code can perform arbitrary actions if executed; therefore the local API deliberately does not run it. A future custom algorithm activation feature must use explicit user trust, isolated processes, resource/time limits, filesystem/network policy and per-platform security testing.

## MATLAB conversion

`POST /api/v1/converters/matlab-to-python` converts a limited syntax subset and reports unsupported source lines. It is not a full MATLAB compiler. MATLAB indexing, matrix algebra, function handles, classes, toolbox APIs and advanced control flow can require manual rewriting.

`POST /api/v1/converters/validate-equivalence` compares user-supplied paired output vectors. It reports tolerance matches and numerical errors. The test only covers the supplied samples and never sets `global_equivalence_proven` to true.

## Optional AI review

`POST /api/v1/algorithm-studio/analyze` performs static contract inspection. If `MORP_AI_API_KEY` is configured, an explicit request can submit source to the configured OpenAI-compatible chat-completions endpoint. Optional environment variables: `MORP_AI_BASE_URL` and `MORP_AI_MODEL`. Source transmission is opt-in and should not be used for confidential or restricted code without permission.

## Known integration boundary

Project snapshots and operator compositions are persistent and exportable. They are not yet auto-registered as executable algorithms in the experiment engine. Custom source must be reviewed and integrated through the plugin/developer contract before it can be used in a benchmark run. Research Lab's existing ablation workflows operate on registered algorithms.
