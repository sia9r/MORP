# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-4932DDF75FD3979B


import json

import pytest

from metaheuristic_lab.provenance import (
    build_manifest,
    generate_signing_keypair,
    merkle_root,
    sign_manifest,
    verify_manifest,
    write_manifest,
)


def test_manifest_detects_changed_missing_and_unexpected_files(tmp_path):
    root = tmp_path / "experiment"
    root.mkdir()
    (root / "runs.csv").write_text("run,best\n1,0.5\n", encoding="utf-8")
    (root / "job_status.json").write_text('{"status":"running"}', encoding="utf-8")
    manifest = write_manifest(root, artifact_type="experiment_result")

    assert manifest["artifact"]["file_count"] == 1
    assert manifest["files"][0]["path"] == "runs.csv"
    assert verify_manifest(root)["integrity_valid"] is True

    (root / "runs.csv").write_text("run,best\n1,0.4\n", encoding="utf-8")
    (root / "extra.txt").write_text("added later", encoding="utf-8")
    result = verify_manifest(root)
    assert result["status"] == "integrity_failed"
    assert result["changed_files"] == ["runs.csv"]
    assert result["unexpected_files"] == ["extra.txt"]

    (root / "runs.csv").unlink()
    result = verify_manifest(root)
    assert result["missing_files"] == ["runs.csv"]


def test_merkle_root_binds_file_paths():
    entry_a = [{"path": "a.csv", "sha256": "0" * 64}]
    entry_b = [{"path": "b.csv", "sha256": "0" * 64}]
    assert merkle_root(entry_a) != merkle_root(entry_b)


def test_manifest_records_context_and_project_metadata(tmp_path):
    (tmp_path / "data.csv").write_text("x\n1\n", encoding="utf-8")
    manifest = build_manifest(
        tmp_path,
        artifact_type="experiment_result",
        project_metadata={"name": "MORP", "author": "sia9r", "version": "0.7.0"},
        context={"dimension": 30, "runs": 3},
    )
    assert manifest["project"]["author"] == "sia9r"
    assert manifest["context"] == {"dimension": 30, "runs": 3}
    assert manifest["artifact"]["hash_algorithm"] == "SHA-256"


def test_manifest_signature_round_trip_and_trusted_key_check(tmp_path):
    pytest.importorskip("cryptography")
    root = tmp_path / "signed"
    root.mkdir()
    (root / "summary.csv").write_text("best\n0.1\n", encoding="utf-8")
    write_manifest(root)
    private_key = tmp_path / "private.pem"
    public_key = tmp_path / "public.pem"
    generate_signing_keypair(private_key, public_key, passphrase="test-passphrase")
    signature = sign_manifest(root, private_key, passphrase="test-passphrase")
    assert signature["algorithm"] == "Ed25519"

    verified = verify_manifest(root, trusted_public_key=public_key)
    assert verified["status"] == "signed_and_verified"
    assert verified["integrity_valid"] is True
    assert verified["signature_valid"] is True
    assert verified["identity_trusted"] is True

    (root / "summary.csv").write_text("best\n0.2\n", encoding="utf-8")
    tampered = verify_manifest(root, trusted_public_key=public_key)
    assert tampered["status"] == "integrity_failed"


def test_symlinks_are_recorded_without_following_their_targets(tmp_path):
    root = tmp_path / "symlinks"
    root.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("external content", encoding="utf-8")
    link = root / "external-link"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not available in this environment")

    manifest = write_manifest(root)
    assert manifest["files"][0]["kind"] == "symlink"
    assert verify_manifest(root)["integrity_valid"] is True

    link.unlink()
    link.symlink_to(tmp_path / "different-target")
    assert verify_manifest(root)["changed_files"] == ["external-link"]


def test_manifest_structure_and_embedded_file_id_are_verified(tmp_path):
    root = tmp_path / "metadata"
    root.mkdir()
    source = root / "module.py"
    source.write_text(
        "# MORP-File-ID: MORP-FILE-ABCDEF0123456789\nvalue = 1\n",
        encoding="utf-8",
    )
    write_manifest(root)
    verified = verify_manifest(root)
    assert verified["manifest_structure_valid"] is True
    assert verified["manifest"]["files"][0]["file_id"] == "MORP-FILE-ABCDEF0123456789"

    manifest_path = root / "provenance.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["artifact"]["file_count"] = 0
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    invalid = verify_manifest(root)
    assert invalid["integrity_valid"] is False
    assert invalid["manifest_structure_valid"] is False
