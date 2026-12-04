<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-6E63D0292B70CDEB
-->

# MORP v0.5.0 — Algorithm Explorer & Designer

## Executable methods represented in the current catalog

| ID | Method | Family | Current implementation |
|---|---|---|---|
| `RandomSearch` | Uniform Random Search | Baseline | Uniform sampling; retained as a pipeline smoke-test baseline |
| `PSO` | Global-best PSO | Swarm | Canonical global-best PSO with linearly decreasing inertia |
| `DE` | DE/rand/1/bin | Evolutionary | Differential mutation, binomial crossover and greedy selection |

The Explorer exposes each method's mathematical update equation, a plain-language explanation,
pseudocode, a computational-work note, and the parameters currently exposed by that specific
implementation.

## Parameter Designer

The browser can create, update, duplicate and delete named numerical parameter profiles for
the current PSO and DE implementations.

### PSO parameters

- `population_size`: integer, 2–1000
- `inertia_start`: 0–1.5
- `inertia_end`: 0–1.5 and no greater than `inertia_start`
- `cognitive`: 0–10
- `social`: 0–10

### DE/rand/1/bin parameters

- `population_size`: integer, 4–1000
- `differential_weight`: 0.0001–2
- `crossover_rate`: 0–1

Profiles are stored locally in `configs/user_algorithm_profiles.json` and excluded from Git
by `.gitignore`. A selected profile is resolved to its base implementation and numerical
parameters when an experiment is created. The selected profile configuration is snapshotted
into the experiment configuration and recorded in the run-level CSV output.

## Safety and scientific scope

The browser does not accept or execute arbitrary Python source. A custom profile is a named,
validated parameter configuration of an existing implementation; it is not a new algorithm.

To add a genuinely new optimizer, implement the shared `OptimizationAlgorithm` contract in
`src/metaheuristic_lab/algorithms/`, register the implementation in the algorithm registry,
document its formulation and provenance, and add tests.

Parameter profiles make controlled parameter studies easier, but they do not automatically
constitute an ablation study. A defensible ablation must identify the component removed or
changed, define the comparison protocol, keep other conditions controlled, and preserve raw
per-run outputs.
