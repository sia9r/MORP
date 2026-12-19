# MORP 1.7.0 — Research Operations Suite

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
