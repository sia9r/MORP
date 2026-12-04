<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-63684900A09085B6
-->

# MORP v0.3.0 — Experiment Studio

## What is new

The Experiment Studio provides a browser-based workflow for configuring and executing
reproducible experiment matrices.

### Configuration

- Select one or multiple registered algorithms.
- Select one or multiple executable classical benchmarks.
- Configure dimension, independent runs, objective-evaluation budget (NFE), population
  size, base random seed and absolute success tolerance.
- Reuse the same seed sequence across algorithms on each benchmark.

### Execution monitoring

- Experiments run in a background worker thread so API polling remains responsive.
- The API reports current algorithm, benchmark, run index, seed, current NFE, best fitness,
  completed runs and overall progress.
- Overall progress combines completed runs with the current run's NFE fraction.

### Output archive

Each completed experiment is stored under `results/<experiment_name>_<job_id>/`:

- `runs.csv` — one row per independent run.
- `convergence.csv` — best-so-far history indexed by NFE.
- `summary.csv` — descriptive statistics grouped by algorithm and function.
- `experiment_config.json` — parameters, selected methods/functions and seed policy.
- `job_status.json` — final job status and output metadata.

## API endpoints

- `POST /api/v1/experiments/jobs` — enqueue a background experiment.
- `GET /api/v1/experiments/jobs` — list recent jobs visible to this API process and persisted completed jobs.
- `GET /api/v1/experiments/jobs/{job_id}` — poll execution status and progress.
- `GET /api/v1/experiments/jobs/{job_id}/files/{filename}` — download an allowed output file.

The synchronous `POST /api/v1/experiments/run` endpoint remains available for scripts.

## Limitations

- Jobs run in a single background thread per submission; there is no parallel scheduler yet.
- Active job state is held in memory and is lost if the API process stops. Completed/failed manifests
  are persisted and loaded on restart.
- There is no cooperative cancellation endpoint in this increment.
- Progress polling is not a WebSocket stream; the browser polls the API.
- Only the currently registered classical functions and Random Search, PSO and DE are exposed.
- Statistical tests are not automatically applied to experiment results.
- This increment does not validate CEC suites or engineering problem models.
