# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-183051C7758403F0

import shutil
import time

from fastapi.testclient import TestClient

import metaheuristic_lab.api as api_module
from metaheuristic_lab.experiments.jobs import ExperimentJobManager


def test_report_api_generates_verifies_and_downloads_pdf(tmp_path, monkeypatch):
    config_source = api_module.ROOT / "configs" / "project.json"
    (tmp_path / "configs").mkdir()
    shutil.copy2(config_source, tmp_path / "configs" / "project.json")

    manager = ExperimentJobManager(tmp_path)
    monkeypatch.setattr(api_module, "job_manager", manager)
    monkeypatch.setattr(api_module, "ROOT", tmp_path)

    job = manager.start({
        "experiment_name": "report_api_test",
        "algorithms": ["RandomSearch"],
        "benchmarks": ["Sphere"],
        "dimension": 2,
        "runs": 1,
        "max_evals": 12,
        "population_size": 4,
        "seed": 91,
        "success_tolerance": 1e-8,
        "algorithm_configurations": {},
    })
    deadline = time.time() + 20
    latest = job
    while time.time() < deadline:
        latest = manager.get(job["job_id"])
        if latest["status"] in {"completed", "failed"}:
            break
        time.sleep(0.05)
    assert latest["status"] == "completed", latest.get("error")

    client = TestClient(api_module.app)
    generated = client.post(f"/api/v1/reports/jobs/{job['job_id']}/generate")
    assert generated.status_code == 200, generated.text
    report_id = generated.json()["report_id"]
    assert report_id.startswith("MORP-RPT-")

    verified = client.get(f"/api/v1/reports/jobs/{job['job_id']}/verify")
    assert verified.status_code == 200
    assert verified.json()["integrity_valid"] is True

    downloaded = client.get(
        f"/api/v1/reports/jobs/{job['job_id']}/files/report.pdf"
    )
    assert downloaded.status_code == 200
    assert downloaded.content.startswith(b"%PDF")

    listing = client.get("/api/v1/reports/jobs")
    assert listing.status_code == 200
    row = next(item for item in listing.json() if item["job"]["job_id"] == job["job_id"])
    assert row["report_available"] is True
    assert row["report_id"] == report_id
