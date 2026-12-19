## [1.7.0] — 2026-12-14\n\n# MORP 1.7.0 — Research Operations Suite

## Added
1. Experiment Queue: persistent sequential queue; queued items survive restart.
2. Automatic Recovery: interrupted queue items are detected and may be explicitly restarted from the beginning. Mid-iteration optimizer-state resume is not implemented.
3. Scientific Preflight: validates selected algorithms/benchmarks, run count, population, NFE, seed, workers, output availability and server-generated matrix compatibility. It does not certify scientific correctness.
4. Reproducibility Package: completed experiment files plus configuration and SHA-256 manifest.
5. Advanced Convergence: exposes stored convergence analytics and explicitly reports when diversity was not recorded.
6. Algorithm Validation Center: lists registry inventory and evidence levels without overstating validation.
7. Smart Notifications: persistent local event log for queue and job terminal state changes.
8. Resource Monitor: CPU/RAM/disk telemetry when psutil is installed; disk-only fallback otherwise.
9. New Research Operations UI page exposing live queue, notifications, validation inventory and resources.

## API
- POST /api/v1/operations/preflight
- POST /api/v1/operations/queue
- GET /api/v1/operations/queue
- POST /api/v1/operations/queue/{queue_id}/cancel
- POST /api/v1/operations/queue/{queue_id}/restart
- GET /api/v1/operations/notifications
- GET /api/v1/operations/resources
- GET /api/v1/operations/algorithm-validation
- GET /api/v1/operations/jobs/{job_id}/reproducibility
- GET /api/v1/operations/jobs/{job_id}/convergence

## Safety and limitations
- Queue is local and sequential; it does not run multiple experiments concurrently.
- Recovery is queue-state recovery and explicit restart from the beginning. True mid-run optimizer checkpoint/resume requires serializing each algorithm's population/RNG/state and is not claimed.
- Shutdown/sleep/hibernate automation is not included in this release; it needs a separate opt-in, OS-specific safety implementation.
- Notifications are in-app/local event records, not email or OS push.
- Scientific preflight checks contracts and configuration, not mathematical validity.
- Validation Center reports evidence levels conservatively.
- Reproducibility ZIP includes experiment artifacts and hashes of selected core source files, not a full immutable environment lock or Git commit.
\n\n## [1.6.7] — 2026-12-14

### PySOA protocol clarity and reproducibility
- Added `pysoa_cec2019_official_with_paper_budget()` to generate an explicit, machine-readable plan using official CEC 2019 dimensions/bounds and the PySOA paper's 30-run / population-30 / 15,000-NFE budget.
- The generated manifest explicitly states that this is not an exact reproduction of Table 3 because the article reports D=10 and [-100,100] for F01-F03, which conflicts with the official 100-Digit Challenge definitions.
- Added validation for run count, population, NFE, seed and success tolerance; added tests for the official mixed-dimension geometry and the seven-algorithm workload.
- No PySOA equations, initialization, or official CEC objective functions were silently modified.

### Validation limits
- Targeted PySOA reference/reproduction/CEC tests passed on the 1.6.6 base (20 tests); the new protocol tests are run for 1.6.7.
- The bundled CEC provider audit loads all 10 official CEC 2019 functions and matches their configured dimensions/bounds; this is not independent MATLAB parity certification.
- CEC 2017 provider audit remains partial because F30 is absent from the bundled provider.
- Full repository test suite and full frontend production build must be run in the target release environment.

## [1.6.0] — 2026-12-13

### Research execution and statistical validation
- Added a resumable, chunked PySOA paper-reproduction runner for the 23 classical functions, CEC 2017 (29 functions × four dimensions), and the official CEC 2019 100-Digit Challenge (per-function dimensions).
- Added `morp-pysoa-cec-audit` for provider integration checks and `morp-pysoa-reproduce` for smoke/full experiments, with run-level provenance and resumable chunks.
- Marked official CEC 2019 functions as fixed-dimension so mixed-dimension experiments cannot mislabel or duplicate their dimensions.
- Extended Friedman output with Kendall's W and degrees of freedom; extended paired Wilcoxon output with zero/nonzero pair counts and rank sums.
- Updated the Statistical Lab to display Kendall's W and nonzero paired sample counts.
- Clarified the one-time CEC provider setup in the cross-platform launcher; the separate GPL-3.0-only provider is never bundled.
- Release packaging excludes cache directories; Update archives are generated from the 1.1.0 baseline without bytecode or pytest caches.

### Scientific limitations retained
- CEC provider integration checks are not independent official C/C++/MATLAB parity certification.
- Comparator source-port parity remains pending for several algorithms; xSCMA-ES remains provisional.
- Classical Appendix A inconsistencies (including F6, F8, F13, F15 and fixed-dimensional bounds/optima) remain explicit and are not silently corrected.
- PySOA Initial Population is unchanged.

# Changelog

## [1.6.1] — 2026-12-14

### Reproduction launcher and release packaging
- Added a Python-only, cross-platform PySOA reproduction bootstrapper. It creates MORP's private `.venv`, installs the core runtime, offers the pinned CEC provider with its GPL-3.0-only notice, and provides smoke/full/plan/audit choices without requiring Node.js or starting the web UI.
- Updated the Windows and macOS reproduction launchers to use the standalone bootstrapper.
- Added a CEC preflight before the full all-suite run; it requires all 126 CEC function instances to load and reports partial provider-reference checks clearly.
- The full-run launcher uses a stable output directory so completed chunks are skipped and interrupted runs can resume by launching the same option again.
- Added a regression test for the Python-only reproduction entry points.
- Added explicit Table 4 presets for exposed comparator parameters; WOA's a2 schedule and the PySOA-table HO/MSA schedules are now configurable. Unresolved GFA/KLA and source-parity differences are recorded in a dedicated Persian mapping document.
- Corrected the cumulative Update archive layout so files extract directly into the MORP repository root (no extra nested `MORP/` directory).
- Rebuilt the cumulative Update from the 1.1.0 baseline and verified that overlay plus the explicit deletion list reconstructs the Full 1.6.1 tree exactly.

### Scientific scope unchanged
- PySOA's original initialization and algorithm equations remain unchanged.
- The full paper matrix has not been run; the full planned matrix remains 67,050 runs and 1,005,750,000 objective evaluations.
- CEC provider functions still require provider integration audit and are not independently certified against official C/C++/MATLAB reference implementations.
- Comparator implementation parity remains pending for several algorithms; xSCMA-ES remains provisional due to the article's inconsistent naming/citation trail.


## 1.5.0 — PySOA Benchmark Suite Preparation

- Added a dedicated 23-function PySOA classical benchmark suite (Appendix A, Tables 19–21) without replacing MORP's existing 17-function general classical catalogue.
- Added explicit opt-in registry/API access for the PySOA classical suite and experiment-runner support for its fixed-dimensional functions.
- Added seeded per-run noise streams for PySOA F7 and common-random-number reuse across algorithms at the same run index.
- Corrected the CEC-2017 adapter to exclude withdrawn F2, yielding the official 29-function set F1 and F3–F30.
- Added PySOA-specific CEC-2017 study preset for D={10,30,50,100}.
- Added CEC-2019 100-Digit Challenge per-function dimensions and bounds (F1=9, F2=16, F3=18, F4–F10=10), instead of forcing a single dimension across all functions.
- Documented two source discrepancies: the PySOA article's CEC-2017 reference points to the constrained track while its experiment describes the bound-constrained suite; its CEC-2019 Table 3 dimensions/bounds for F1–F3 conflict with the official 100-Digit Challenge technical report.
- Added benchmark manifests, scientific caveats, provider integration tests and suite-level tests. No CEC technical-report parity claim is made until the optional provider and official reference data are tested in the target environment.


## 1.4.0 — Final PySOA Comparator Candidates, Batch 03

- Added TS (Transit Search), COVIDOA and xSCMA-ES candidates to the algorithm registry and catalog.
- Added source citations, Table 4 parameter defaults, exact-NFE execution and metadata for each candidate.
- Corrected comparator identification: PySOA reference [9] is Karmakar et al. (2023), the xSCMA-ES paper; it is not vanilla CMA-ES.
- Marked TS and COVIDOA as paper-derived pending author MATLAB parity; marked xSCMA-ES as provisional because full publisher equations were not accessible during this build.
- Added research notes and tests for Batch 03.


## 1.3.0 — Research Comparator Baselines, Batch 02

- Added five registered PySOA-paper comparator candidates: Hippopotamus Optimization (HO), Mantis Search Algorithm (MSA), Pelican Optimization Algorithm (POA), Gyro Fireworks Algorithm (GFA), and Kirchhoff's Law Algorithm (KLA).
- Added HO from the public author MATLAB reference equations/source review; exact NFE stopping is adapted to MORP.
- Added an independent paper-derived original MSA implementation (not Moth Search Algorithm and not Mantis Shrimp Optimization); author MATLAB archive is not redistributed or directly ported.
- Added POA using the original paper's exploration/exploitation equations and the decaying exploitation schedule stated in PySOA Table 4.
- Added the four-stage GFA paper formulation and documented the mismatch between PySOA Table 4's FWA-like spark parameters and the cited GFA paper's parameterization.
- Added a KLA paper-derived KCL/current-flow implementation; OCR ambiguity in the printed equations and MATLAB parity remain explicitly unresolved.
- Added per-algorithm scientific notes, parameter schemas, sources, exact-NFE tests, and registry/catalog entries.
- Expanded release audit to 25 built-in algorithms and 517 checks.


## 1.2.0 — Research Comparator Baselines

- Added four registered comparison candidates: HSO, BPBO, DMOA and the original Snake Optimizer (SO).
- Ported HSO from the author MATLAB reference implementation and recorded its MIT attribution.
- Added paper-derived BPBO and SO implementations using the published hunting and snake-behavior equations.
- Added a paper-derived DMOA candidate and explicitly documented the ambiguity in the published movement-vector expression.
- Added per-algorithm scientific provenance and validation-status metadata; MATLAB parity is not claimed where it has not been tested.
- Added exact-NFE, bounds, determinism and registry tests for the four candidates.
- Updated the release audit matrix from 16 to 20 registered algorithms.
- Added a batch-01 source and reproducibility dossier for the PySOA comparator set.

## 1.1.0 — Algorithm Studio & Research Development

- Expanded the built-in optimizer registry from 8 to 16 methods with first-party implementations of Firefly Algorithm (FA), Bat Algorithm (BA), Sine Cosine Algorithm (SCA), Harmony Search (HS), Cuckoo Search (CS), Moth-Flame Optimizer (MFO), Salp Swarm Algorithm (SSA), and Ant Lion Optimizer (ALO).
- Added documented parameter schemas, update equations, pseudocode and literature references for the eight new methods.
- Added a reusable operator library for initialization, selection, mutation and boundary repair.
- Added Algorithm Studio UI for Python source editing/import, project creation, version snapshots, component metadata, code generation, project ZIP export and VS Code URI handoff.
- Added conservative MATLAB-to-Python subset conversion with unsupported-line diagnostics.
- Added static Python AST/optimizer-contract inspection; user code is not executed by the local API.
- Added opt-in AI source review through an environment-configured OpenAI-compatible endpoint.
- Added paired MATLAB/Python output comparison with absolute and relative tolerances; results are explicitly scoped to supplied test vectors.
- Expanded English and Persian README documentation, API notes, algorithm catalog and converter limitations.
- Updated release identity to 1.1.0.

## 1.0.0 — Unified Research Optimization Platform

- Consolidated the previous 0.21–0.26 roadmap and introduced a unified multiobjective optimization API surface and Pareto-quality indicators.
- Preserved the workflow library, plugin manager, engineering optimization, experiment orchestration, statistics, provenance and ProofMark reporting.

See `docs/` for the detailed historical release notes and validation reports.
