from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import threading
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ResearchOperations:
    """Persistent local research-operations services for MORP experiments."""

    def __init__(self, root: Path, job_manager: Any):
        self.root = Path(root).resolve()
        self.job_manager = job_manager
        self.state_dir = self.root / "results" / ".morp_ops"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.queue_file = self.state_dir / "queue.json"
        self.events_file = self.state_dir / "notifications.jsonl"
        self._lock = threading.RLock()
        self._worker: threading.Thread | None = None
        self._queue = self._load_queue()
        self._recover_queue()
        self._start_worker()


    def _start_monitor(self) -> None:
        if self._monitor and self._monitor.is_alive():
            return
        self._monitor = threading.Thread(target=self._monitor_jobs, daemon=True, name="morp-notification-monitor")
        self._monitor.start()

    def _monitor_jobs(self) -> None:
        while True:
            try:
                for state in self.job_manager.list(100):
                    job_id = str(state.get("job_id", ""))
                    status = str(state.get("status", "unknown"))
                    previous = self._seen_job_status.get(job_id)
                    if previous != status and status in {"completed", "failed"}:
                        kind = "experiment_completed" if status == "completed" else "experiment_failed"
                        self._event(kind, f"Experiment {status}", job_id=job_id,
                                    experiment_name=state.get("experiment_name"),
                                    error=state.get("error"))
                    self._seen_job_status[job_id] = status
            except Exception:
                pass
            time.sleep(2.0)

    def _load_queue(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.queue_file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def _save_queue(self) -> None:
        tmp = self.queue_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._queue, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.queue_file)

    def _event(self, kind: str, message: str, **details: Any) -> None:
        row = {"event_id": uuid4().hex[:12], "timestamp": utc_now(),
               "kind": kind, "message": message, "details": details}
        with self._lock:
            with self.events_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def _recover_queue(self) -> None:
        # A queued item is safe to resume because it has not started. An interrupted
        # running item is marked interrupted rather than pretending in-memory state
        # can resume at an arbitrary optimizer iteration.
        for item in self._queue:
            if item.get("status") == "running":
                item["status"] = "interrupted"
                item["updated_at"] = utc_now()
                item["note"] = "Process restarted; this run requires explicit restart from the beginning."
        self._save_queue()

    def enqueue(self, config: dict[str, Any]) -> dict[str, Any]:
        item = {"queue_id": uuid4().hex[:12], "status": "queued",
                "created_at": utc_now(), "updated_at": utc_now(),
                "config": config, "job_id": None}
        with self._lock:
            self._queue.append(item)
            self._save_queue()
        self._event("queue_added", "Experiment added to queue", queue_id=item["queue_id"])
        self._start_worker()
        return {k: v for k, v in item.items() if k != "config"}

    def queue_status(self) -> dict[str, Any]:
        with self._lock:
            return {"items": [{k: v for k, v in x.items() if k != "config"} for x in self._queue],
                    "queued": sum(x["status"] == "queued" for x in self._queue),
                    "running": sum(x["status"] == "running" for x in self._queue),
                    "interrupted": sum(x["status"] == "interrupted" for x in self._queue)}

    def cancel_queue_item(self, queue_id: str) -> dict[str, Any]:
        with self._lock:
            item = next((x for x in self._queue if x["queue_id"] == queue_id), None)
            if not item:
                raise KeyError(queue_id)
            if item["status"] != "queued":
                raise ValueError("Only queued items can be cancelled.")
            item["status"] = "cancelled"
            item["updated_at"] = utc_now()
            self._save_queue()
        self._event("queue_cancelled", "Queued experiment cancelled", queue_id=queue_id)
        return {"queue_id": queue_id, "status": "cancelled"}

    def restart_interrupted(self, queue_id: str) -> dict[str, Any]:
        with self._lock:
            item = next((x for x in self._queue if x["queue_id"] == queue_id), None)
            if not item:
                raise KeyError(queue_id)
            if item["status"] != "interrupted":
                raise ValueError("Queue item is not interrupted.")
            item["status"] = "queued"
            item["job_id"] = None
            item["updated_at"] = utc_now()
            item["note"] = "Explicit restart from the beginning; no mid-run checkpoint is claimed."
            self._save_queue()
        self._start_worker()
        return {"queue_id": queue_id, "status": "queued", "restart_mode": "from_beginning"}

    def _start_worker(self) -> None:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return
            self._worker = threading.Thread(target=self._work_queue, daemon=True, name="morp-experiment-queue")
            self._worker.start()

    def _work_queue(self) -> None:
        while True:
            with self._lock:
                item = next((x for x in self._queue if x["status"] == "queued"), None)
                if item is None:
                    self._save_queue()
                    return
                item["status"] = "running"
                item["updated_at"] = utc_now()
                self._save_queue()
                config = dict(item["config"])
            try:
                job = self.job_manager.start(config)
                with self._lock:
                    item["job_id"] = job.get("job_id")
                    self._save_queue()
                self._event("queue_job_started", "Queued experiment started", queue_id=item["queue_id"], job_id=item.get("job_id"))
                while True:
                    state = self.job_manager.get(str(item.get("job_id")))
                    if not state or state.get("status") in {"completed", "failed"}:
                        break
                    time.sleep(1.0)
                final_status = state.get("status", "failed") if state else "failed"
                with self._lock:
                    item["status"] = "completed" if final_status == "completed" else "failed"
                    item["updated_at"] = utc_now()
                    item["result_status"] = final_status
                    self._save_queue()
                self._event("queue_job_finished", "Queued experiment finished", queue_id=item["queue_id"],
                            job_id=item.get("job_id"), status=final_status)
            except Exception as exc:
                with self._lock:
                    item["status"] = "failed"
                    item["updated_at"] = utc_now()
                    item["error"] = f"{type(exc).__name__}: {exc}"
                    self._save_queue()
                self._event("queue_job_failed", "Queued experiment failed", queue_id=item["queue_id"], error=str(exc))

    def preflight(self, config: dict[str, Any], plan: dict[str, Any] | None = None) -> dict[str, Any]:
        checks = []
        def add(name: str, ok: bool, detail: str, severity: str = "error"):
            checks.append({"name": name, "passed": bool(ok), "detail": detail,
                           "severity": severity if not ok else "ok"})
        algorithms = config.get("algorithms", [])
        benchmarks = config.get("benchmarks", [])
        runs = int(config.get("runs", 0))
        pop = int(config.get("population_size", 0))
        nfe = int(config.get("max_evals", 0))
        workers = int(config.get("workers", 1))
        add("algorithms", bool(algorithms), f"{len(algorithms)} algorithms selected")
        add("benchmarks", bool(benchmarks), f"{len(benchmarks)} benchmarks selected")
        add("runs", runs > 0, f"Independent runs: {runs}")
        add("population", pop >= 2, f"Population size: {pop}")
        add("nfe", nfe >= pop, f"Maximum objective evaluations: {nfe}")
        add("seed", int(config.get("seed", -1)) >= 0, f"Base seed: {config.get('seed')}")
        add("workers", 1 <= workers <= 16, f"Workers: {workers}")
        add("output_root", self.job_manager.results_root.is_dir(), "Results directory is available")
        if plan is not None:
            add("matrix_compatibility", bool(plan.get("is_valid")), 
                f"Ready cells: {plan.get('counts', {}).get('ready_cells', 0)}; incompatible: {plan.get('counts', {}).get('incompatible_cells', 0)}")
        else:
            add("matrix_compatibility", False, "No server-generated experiment plan supplied")
        errors = [x for x in checks if not x["passed"] and x["severity"] == "error"]
        warnings = []
        if config.get("dimensions") and len(config["dimensions"]) > 1:
            warnings.append("Multiple dimensions selected; fixed-dimension benchmarks may be de-duplicated by the runner.")
        return {"status": "passed" if not errors else "blocked", "can_launch": not errors,
                "checks": checks, "warnings": warnings, "created_at": utc_now(),
                "note": "Preflight checks configuration and plan compatibility; it does not prove scientific correctness of algorithm implementations or benchmark providers."}

    def notifications(self, limit: int = 100) -> list[dict[str, Any]]:
        if not self.events_file.exists():
            return []
        rows = []
        for line in self.events_file.read_text(encoding="utf-8").splitlines()[-limit:]:
            try: rows.append(json.loads(line))
            except json.JSONDecodeError: continue
        return rows[::-1]

    def validation_inventory(self) -> dict[str, Any]:
        from metaheuristic_lab.algorithms.registry import get_algorithm_registry
        registry = get_algorithm_registry()
        rows = []
        for name in registry.names():
            rows.append({"algorithm": name, "status": "registered",
                         "validation_level": "registry_available",
                         "evidence": "Algorithm is registered; this alone is not reference-vector or paper-parity validation."})
        return {"algorithms": rows, "levels": [
            "registered", "unit_tested", "reference_vector_tested",
            "source_parity_reviewed", "independently_validated"
        ], "warning": "Validation levels are evidence labels; MORP does not infer scientific validation from registry presence."}

    def resource_monitor(self) -> dict[str, Any]:
        try:
            import psutil
            vm = psutil.virtual_memory()
            cpu = psutil.cpu_percent(interval=0.15)
            return {"cpu_percent": cpu, "memory_percent": vm.percent,
                    "memory_used_bytes": vm.used, "memory_total_bytes": vm.total,
                    "disk_free_bytes": shutil.disk_usage(self.root).free,
                    "process_count": len(psutil.pids()), "platform": platform.platform(),
                    "timestamp": utc_now()}
        except ImportError:
            usage = shutil.disk_usage(self.root)
            return {"cpu_percent": None, "memory_percent": None,
                    "memory_used_bytes": None, "memory_total_bytes": None,
                    "disk_free_bytes": usage.free, "process_count": None,
                    "platform": platform.platform(), "timestamp": utc_now(),
                    "note": "Install psutil to enable CPU and RAM telemetry."}

    def reproducibility_zip(self, job_id: str) -> Path:
        state = self.job_manager.get(job_id)
        if not state or state.get("status") != "completed":
            raise ValueError("A completed experiment is required.")
        out_dir = Path(state["output_dir"]).resolve()
        if not out_dir.is_relative_to(self.job_manager.results_root.resolve()):
            raise ValueError("Experiment output path is outside results.")
        target = self.state_dir / f"reproducibility_{job_id}.zip"
        manifest = {"schema": "morp-reproducibility-v1", "created_at": utc_now(),
                    "job_id": job_id, "project_version": "1.7.0",
                    "experiment_config": state.get("config", {}),
                    "files": [], "limitations": [
                        "Source snapshot is represented by hashes of available project files, not a full VCS commit.",
                        "Runtime environment and hardware may affect bitwise reproducibility."
                    ]}
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(out_dir.iterdir()):
                if path.is_file() and path.name in self.job_manager.ALLOWED_FILES:
                    data = path.read_bytes()
                    zf.writestr(f"experiment/{path.name}", data)
                    manifest["files"].append({"path": path.name, "size": len(data),
                                              "sha256": hashlib.sha256(data).hexdigest()})
            source_files = [self.root / "src/metaheuristic_lab/algorithms/pysoa.py",
                            self.root / "src/metaheuristic_lab/experiments/batch.py"]
            for path in source_files:
                if path.is_file():
                    data = path.read_bytes()
                    manifest["files"].append({"path": str(path.relative_to(self.root)),
                                              "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
            zf.writestr("reproducibility_manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
        return target
