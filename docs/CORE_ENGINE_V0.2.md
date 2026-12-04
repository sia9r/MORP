<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-6799594437E08531
-->

# MORP v0.2.0 — Core Engine Increment

## Delivered in this increment

- Continuous problem model with scalar or per-coordinate bounds.
- Centralized objective evaluator with strict NFE budget enforcement.
- Common optimizer contract and normalized result object.
- Algorithm factory registry.
- Three initial continuous minimization methods:
  - Random Search (smoke-test/simple baseline)
  - Global-best Particle Swarm Optimization (PSO)
  - Differential Evolution (DE/rand/1/bin)
- Multi-algorithm × multi-benchmark × multi-seed experiment runner.
- CSV exports for run-level results, convergence histories, and summaries.
- JSON export of experiment configuration and seed policy.
- FastAPI endpoints for algorithm discovery and experiment execution.
- Automated tests for reproducibility, NFE accounting, and batch outputs.

## Scientific scope and limitations

This is an initial core-engine increment, not a claim that the platform is publication-ready.
The PSO and DE implementations are transparent baseline implementations and should be
cross-checked against trusted references before being used as primary scientific evidence.
CEC suites are deliberately not registered as validated benchmarks in this increment.
The current benchmark catalog contains five classical continuous functions.

## Run tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## Start the local API

```bash
uvicorn metaheuristic_lab.api:app --reload
```

## Run an experiment through the API

Send a POST request to `/api/v1/experiments/run`:

```json
{
  "algorithms": ["RandomSearch", "PSO", "DE"],
  "benchmarks": ["Sphere", "Rastrigin", "Ackley"],
  "dimension": 30,
  "runs": 10,
  "max_evals": 15000,
  "population_size": 30,
  "seed": 2026,
  "experiment_name": "baseline_001"
}
```

The API stores `runs.csv`, `convergence.csv`, `summary.csv`, and
`experiment_config.json` under `results/baseline_001/`.
