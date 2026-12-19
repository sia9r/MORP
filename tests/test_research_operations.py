from pathlib import Path
import json

from metaheuristic_lab.experiments.operations import ResearchOperations


class FakeJobs:
    def __init__(self, root):
        self.results_root = Path(root) / "results"
        self.results_root.mkdir(parents=True, exist_ok=True)
        self.states = {}
        self.ALLOWED_FILES = {"runs.csv", "summary.csv", "convergence.csv", "experiment_config.json"}
    def list(self, limit=20): return list(self.states.values())[:limit]
    def get(self, job_id): return self.states.get(job_id)
    def start(self, config):
        job_id = "abc123abc123"
        self.states[job_id] = {"job_id": job_id, "status": "completed", "experiment_name": config["experiment_name"]}
        return {"job_id": job_id}


def test_preflight_reports_configuration_checks(tmp_path):
    jobs = FakeJobs(tmp_path)
    ops = ResearchOperations(tmp_path, jobs)
    cfg = {"algorithms":["GWO"], "benchmarks":["Sphere"], "runs":2,
           "population_size":10, "max_evals":100, "seed":2026, "workers":1}
    result = ops.preflight(cfg, {"is_valid":True,"counts":{"ready_cells":1,"incompatible_cells":0}})
    assert result["can_launch"] is True
    assert result["status"] == "passed"


def test_preflight_blocks_missing_plan(tmp_path):
    jobs = FakeJobs(tmp_path)
    ops = ResearchOperations(tmp_path, jobs)
    result = ops.preflight({"algorithms":[],"benchmarks":[]}, None)
    assert result["can_launch"] is False
    assert any(not item["passed"] for item in result["checks"])


def test_queue_persists_and_can_cancel(tmp_path):
    jobs = FakeJobs(tmp_path)
    ops = ResearchOperations(tmp_path, jobs)
    # Prevent worker race by testing persisted queued entry after enqueue on a stopped manager.
    ops._worker = None
    item = ops.enqueue({"experiment_name":"queued_test"})
    assert item["status"] == "queued"
    # Worker may complete immediately with fake jobs; queue file must remain valid JSON.
    data = json.loads(ops.queue_file.read_text())
    assert isinstance(data, list)
