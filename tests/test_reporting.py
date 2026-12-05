# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-CC0FA62B43424890

import json

from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.reporting.proofmark import (
    apply_image_proofmark,
    generate_research_report,
    verify_research_report,
)
from metaheuristic_lab.provenance import generate_signing_keypair, verify_manifest


def _experiment(tmp_path):
    source = tmp_path / "experiment"
    run_experiment_suite(
        algorithm_names=["RandomSearch", "PSO"],
        benchmark_names=["Sphere"],
        dimension=3,
        runs=2,
        max_evals=30,
        population_size=5,
        base_seed=71,
        output_dir=source,
    )
    return source


def test_report_generation_has_watermark_qr_proof_and_manifest(tmp_path):
    source = _experiment(tmp_path)
    destination = tmp_path / "reports" / "sample"
    generated = generate_research_report(source, destination)

    assert generated["report_id"].startswith("MORP-RPT-")
    assert (destination / "report.pdf").read_bytes().startswith(b"%PDF")
    assert (destination / "report.qr.png").read_bytes().startswith(b"\x89PNG")
    proof = json.loads((destination / "report.proof.json").read_text(encoding="utf-8"))
    assert proof["report_id"] == generated["report_id"]
    assert proof["source"]["merkle_root"] == generated["source_merkle_root"]
    assert proof["report"]["watermark"]["visible"] is True
    assert (destination / "provenance.json").is_file()

    verified = verify_research_report(destination)
    assert verified["integrity_valid"] is True
    assert verified["status"] == "integrity_verified"
    assert verify_manifest(source)["integrity_valid"] is True


def test_report_verifier_detects_pdf_and_manifest_tampering(tmp_path):
    source = _experiment(tmp_path)
    destination = tmp_path / "report"
    generate_research_report(source, destination)

    pdf = destination / "report.pdf"
    pdf.write_bytes(pdf.read_bytes() + b"\nmodified")
    verified = verify_research_report(destination)
    assert verified["integrity_valid"] is False
    assert verified["pdf_valid"] is False
    assert verified["status"] == "integrity_failed"


def test_report_generation_refuses_modified_source_experiment(tmp_path):
    source = _experiment(tmp_path)
    with (source / "summary.csv").open("a", encoding="utf-8") as handle:
        handle.write("\n")
    try:
        generate_research_report(source, tmp_path / "report")
    except ValueError as exc:
        assert "provenance verification failed" in str(exc)
    else:
        raise AssertionError("tampered source experiment should not be reportable")


def test_png_image_proofmark_adds_metadata_and_visible_mark(tmp_path):
    from PIL import Image

    source = tmp_path / "chart.png"
    Image.new("RGB", (480, 320), "white").save(source)
    destination = tmp_path / "chart_morp.png"
    result = apply_image_proofmark(
        source,
        destination,
        report_id="MORP-RPT-TEST",
        source_merkle_root="a" * 64,
    )
    assert result["metadata_marker_written"] is True
    assert result["visible_watermark_written"] is True
    marked = Image.open(destination)
    assert "MORP-ProofMark" in marked.info
    assert marked.size == (480, 320)



def test_signed_report_verifies_only_with_trusted_public_key(tmp_path):
    import pytest

    pytest.importorskip("cryptography")
    source = _experiment(tmp_path)
    private_key = tmp_path / "report-private.pem"
    public_key = tmp_path / "report-public.pem"
    generate_signing_keypair(
        private_key,
        public_key,
        passphrase="morp-test-passphrase",
    )
    destination = tmp_path / "signed-report"
    generated = generate_research_report(
        source,
        destination,
        private_key_path=private_key,
        passphrase="morp-test-passphrase",
    )
    assert generated["signed"] is True
    trusted = verify_research_report(destination, trusted_public_key=public_key)
    assert trusted["integrity_valid"] is True
    assert trusted["status"] == "signed_and_verified"
    assert trusted["identity_trusted"] is True
