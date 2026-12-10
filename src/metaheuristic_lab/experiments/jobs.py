# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-FC392B1CE7F24A4E

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock, Thread
from typing import Any
import json
import re
import uuid

from metaheuristic_lab.experiments.batch import run_experiment_suite


class ExperimentJobManager:
    """Run experiment suites in background threads and expose pollable state.

    Job state is held in memory while the API process is alive. Completed job
    manifests and experiment outputs are persisted under ``results/``.
    """

    ALLOWED_FILES = {
        "runs.csv",
        "convergence.csv",
        "summary.csv",
        "experiment_config.json",
        "job_status.json",
        "ablation_design.json",
        "analytics.json",
        "analysis_report.md",
        "provenance.json",
        "provenance.sig.json",
    }

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()
        self.results_root = self.project_root / "results"
        self._lock = Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._load_completed_manifests()

    def _load_completed_manifests(self) -> None:
        if not self.results_root.exists():
            return
        for manifest in self.results_root.glob("*/job_status.json"):
            try:
                state = json.loads(manifest.read_text(encoding="utf-8"))
                job_id = state.get("job_id")
                if job_id and state.get("status") in {"completed", "failed"}:
                    self._jobs[job_id] = state
            except (OSError, json.JSONDecodeError):
                continue

    def _persist(self, state: dict[str, Any]) -> None:
        output_dir = Path(state["output_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "job_status.json").write_text(
            json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def start(self, config: dict[str, Any]) -> dict[str, Any]:
        job_id = uuid.uuid4().hex[:12]
        experiment_name = str(config["experiment_name"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+", experiment_name):
            raise ValueError("experiment_name may contain only letters, numbers, '_' and '-'")

        dimensions = config.get("dimensions") or [config.get("dimension", 30)]
        total_runs = (
            len(config["algorithms"]) * len(config["benchmarks"])
            * len(dimensions) * int(config["runs"])
        )
        output_dir = self.results_root / f"{experiment_name}_{job_id}"
        state: dict[str, Any] = {
            "job_id": job_id,
            "experiment_name": experiment_name,
            "study_type": str(config.get("study_type", "standard")),
            "status": "queued",
            "progress_percent": 0.0,
            "completed_runs": 0,
            "total_runs": total_runs,
            "current_algorithm": None,
            "current_function": None,
            "current_dimension": None,
            "dimensions": list(dimensions),
            "current_run": None,
            "current_seed": None,
            "current_nfe": 0,
            "max_evals": int(config["max_evals"]),
            "best_fitness": None,
            "runtime_seconds": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "finished_at": None,
            "output_dir": str(output_dir.resolve()),
            "files": [],
            "summary": [],
            "error": None,
            "config": config,
        }
        with self._lock:
            self._jobs[job_id] = state
        self._persist(deepcopy(state))

        thread = Thread(target=self._execute, args=(job_id, config), daemon=True,
                        name=f"morp-experiment-{job_id}")
        thread.start()
        return self.get(job_id) or {}

    def _execute(self, job_id: str, config: dict[str, Any]) -> None:
        with self._lock:
            self._jobs[job_id]["status"] = "running"

        def on_progress(event: dict[str, Any]) -> None:
            with self._lock:
                state = self._jobs.get(job_id)
                if state is None:
                    return
                event_type = event.get("event")
                if event_type == "run_started":
                    state["best_fitness"] = None
                    state["runtime_seconds"] = None
                state["current_algorithm"] = event.get("algorithm", state["current_algorithm"])
                state["current_function"] = event.get("function", state["current_function"])
                state["current_dimension"] = event.get("dimension", state["current_dimension"])
                state["current_run"] = event.get("run", state["current_run"])
                state["current_seed"] = event.get("seed", state["current_seed"])
                state["current_nfe"] = int(event.get("nfe", state["current_nfe"]))
                state["max_evals"] = int(event.get("max_evals", state["max_evals"]))
                live_best = event.get("best_fitness", event.get("best_so_far"))
                if live_best is not None:
                    state["best_fitness"] = float(live_best)
                if event.get("runtime_seconds") is not None:
                    state["runtime_seconds"] = float(event["runtime_seconds"])
                state["completed_runs"] = int(event.get("completed_runs", state["completed_runs"]))
                total = max(1, int(state["total_runs"]))
                current_fraction = min(1.0, state["current_nfe"] / max(1, state["max_evals"]))
                if event_type == "run_completed":
                    current_fraction = 0.0
                state["progress_percent"] = min(
                    100.0,
                    100.0 * (state["completed_runs"] + current_fraction) / total,
                )

        try:
            experiment_metadata = dict(config.get("experiment_metadata", {}))
            experiment_metadata.setdefault("experiment_name", str(config.get("experiment_name", "experiment")))
            result = run_experiment_suite(
                algorithm_names=list(config["algorithms"]),
                benchmark_names=list(config["benchmarks"]),
                dimension=(list(config.get("dimensions") or [int(config["dimension"])])),
                runs=int(config["runs"]),
                max_evals=int(config["max_evals"]),
                population_size=int(config["population_size"]),
                base_seed=int(config["seed"]),
                output_dir=self._jobs[job_id]["output_dir"],
                success_tolerance=float(config.get("success_tolerance", 1e-8)),
                progress_callback=on_progress,
                algorithm_configurations=dict(config.get("algorithm_configurations", {})),
                experiment_metadata=experiment_metadata,
                workers=int(config.get("workers", 1)),
            )
            with self._lock:
                state = self._jobs[job_id]
                state.update({
                    "status": "completed",
                    "progress_percent": 100.0,
                    "completed_runs": state["total_runs"],
                    "summary": result["summary"],
                    "files": result["files"],
                    "finished_at": datetime.now(timezone.utc).isoformat(),
                    "error": None,
                })
                final_state = deepcopy(state)
            self._persist(final_state)
        except Exception as exc:  # surfaced to the UI; full trace remains in server logs
            with self._lock:
                state = self._jobs[job_id]
                state.update({
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                    "finished_at": datetime.now(timezone.utc).isoformat(),
                })
                final_state = deepcopy(state)
            self._persist(final_state)

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            state = self._jobs.get(job_id)
            return deepcopy(state) if state is not None else None

    def list(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._lock:
            items = sorted(
                self._jobs.values(), key=lambda item: item.get("created_at", ""), reverse=True
            )[:limit]
            return [deepcopy(item) for item in items]

    def file_path(self, job_id: str, filename: str) -> Path | None:
        if filename not in self.ALLOWED_FILES:
            return None
        state = self.get(job_id)
        if state is None or state.get("status") != "completed":
            return None
        path = (Path(state["output_dir"]) / filename).resolve()
        if not path.is_relative_to(self.results_root.resolve()):
            return None
        return path if path.is_file() else None
