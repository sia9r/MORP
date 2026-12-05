<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-92CB0847671B4167
-->

# Architecture
The scientific core is independent of the GUI. Algorithms implement a common interface. Benchmark problems expose objective, bounds, dimension, and reference metadata. Engineering problems return objective and explicit constraint diagnostics. Experiments preserve raw runs and provenance. The API and GUI are clients of the core.

Current implementation: five classical functions, one Random Search smoke-test algorithm, basic API endpoints, and starter statistical helpers. CEC and engineering entries are scaffolds pending authoritative source verification.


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
