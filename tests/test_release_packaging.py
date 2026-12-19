# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RELEASE-PACKAGING-TESTS-0120

from __future__ import annotations

import zipfile

import pytest

from scripts.package_release import package_project, validate_archive


def _minimal_project(root):
    files = {
        "pyproject.toml": '[project]\nname = "morp"\nversion = "1.1.0"\n',
        "src/metaheuristic_lab/__init__.py": '__version__ = "1.1.0"\n',
        "src/metaheuristic_lab/api.py": 'app = FastAPI(version="1.1.0")\n',
        "apps/web/package.json": '{"version": "1.1.0"}\n',
        "configs/project.json": '{"version": "1.1.0"}\n',
        "CITATION.cff": "version: 1.1.0\n",
        "README.md": "# MORP\n",
        "README.fa.md": "# MORP\n",
        "LICENSE": "Apache-2.0\n",
        "NOTICE": "Notice\n",
        "SECURITY.md": "Security\n",
        "CHANGELOG.md": "Changelog\n",
        "docs/RELEASE_VALIDATION_V0.17.md": "Validation 0.17\n",
        "docs/UNIVERSAL_EXPERIMENT_BUILDER_V0.17.md": "Universal builder\n",
        "docs/RELEASE_VALIDATION_V0.18.md": "Validation 0.18\n",
        "docs/WORKSPACE_UI_UX_V0.18.md": "Workspace UI UX\n",
        "docs/RELEASE_VALIDATION_V0.19.md": "Validation 0.19\n",
        "docs/WORKFLOW_LIBRARY_V0.19.md": "Workflow library\n",
        "docs/PLUGIN_MANAGER_V0.20.md": "Plugin manager\n",
        "docs/RELEASE_VALIDATION_V0.20.md": "Validation 0.20\n",
        "docs/UNIFIED_OPTIMIZATION_V1.0.md": "Unified optimization\n",
        "docs/RELEASE_VALIDATION_V1.0.md": "Validation 1.0\n",
        "docs/RELEASE_VALIDATION_V1.1.md": "Validation 1.1\n",
        "docs/RELEASE_VALIDATION_V1.6.md": "Validation 1.6\n",
        "docs/research/pysoa_reproduction/README.fa.md": "PySOA reproduction\n",
        "docs/ALGORITHM_STUDIO_V1.1.md": "Algorithm Studio\n",
        "docs/ALGORITHM_CATALOG_V1.1.md": "Algorithm Catalog\n",
        "docs/MATLAB_CONVERTER_SCOPE_V1.1.md": "Converter scope\n",
        "docs/audits/v1.1/classical/release_audit.json": "{}\n",
        "docs/audits/v1.1/classical/release_audit.md": "Audit\n",
        "docs/audits/v1.1/classical/provenance.json": "{}\n",
        "docs/audits/v1.0/classical/release_audit.json": "{}\n",
        "docs/audits/v1.0/classical/release_audit.md": "Classical audit\n",
        "docs/audits/v1.0/classical/provenance.json": "{}\n",
        "docs/audits/v1.0/engineering/engineering_audit.json": "{}\n",
        "docs/audits/v1.0/engineering/engineering_audit.md": "Engineering audit\n",
        "docs/audits/v1.0/engineering/provenance.json": "{}\n",
        "docs/audits/v0.20/classical/release_audit.json": "{}\n",
        "docs/audits/v0.20/classical/release_audit.md": "Classical audit\n",
        "docs/audits/v0.20/classical/provenance.json": "{}\n",
        "docs/audits/v0.20/engineering/engineering_audit.json": "{}\n",
        "docs/audits/v0.20/engineering/engineering_audit.md": "Engineering audit\n",
        "docs/audits/v0.20/engineering/provenance.json": "{}\n",
        "docs/audits/v0.19/classical/release_audit.json": "{}\n",
        "docs/audits/v0.19/classical/release_audit.md": "Classical audit\n",
        "docs/audits/v0.19/classical/provenance.json": "{}\n",
        "docs/audits/v0.19/engineering/engineering_audit.json": "{}\n",
        "docs/audits/v0.19/engineering/engineering_audit.md": "Engineering audit\n",
        "docs/audits/v0.19/engineering/provenance.json": "{}\n",
        "docs/audits/v0.18/classical/release_audit.json": "{}\n",
        "docs/audits/v0.18/classical/release_audit.md": "Classical audit\n",
        "docs/audits/v0.18/classical/provenance.json": "{}\n",
        "docs/audits/v0.18/engineering/engineering_audit.json": "{}\n",
        "docs/audits/v0.18/engineering/engineering_audit.md": "Engineering audit\n",
        "docs/audits/v0.18/engineering/provenance.json": "{}\n",
        "docs/audits/v0.17/classical/release_audit.json": "{}\n",
        "docs/audits/v0.17/classical/release_audit.md": "Classical audit\n",
        "docs/audits/v0.17/classical/provenance.json": "{}\n",
        "docs/audits/v0.17/engineering/engineering_audit.json": "{}\n",
        "docs/audits/v0.17/engineering/engineering_audit.md": "Engineering audit\n",
        "docs/audits/v0.17/engineering/provenance.json": "{}\n",
        "docs/RELEASE_VALIDATION_V0.16.md": "Validation\n",
        "docs/CEC_MULTI_BENCHMARK_EXPLORER_V0.16.md": "CEC explorer\n",
        "docs/RELEASE_VALIDATION_V0.15.md": "Previous validation\n",
        "docs/DYNAMIC_REGISTRY_FOUNDATION_V0.15.md": "Dynamic registry\n",
        "docs/ENGINEERING_EXPANSION_V0.14.md": "Engineering\n",
        "docs/CEC_AND_ENGINEERING_V0.13.md": "CEC and engineering\n",
        "docs/RELEASE_AUDIT_PROTOCOL_V0.12.md": "Audit\n",
        "src/metaheuristic_lab/benchmarks/cec_audit.py": "def main(): pass\n",
        "src/metaheuristic_lab/metadata.py": "# shared metadata\n",
        "src/metaheuristic_lab/engineering/benchmark_audit.py": "# audit\n",
        "src/metaheuristic_lab/engineering/catalog.json": '{"release": "1.1.0"}\n',
        "src/metaheuristic_lab/validation/release_audit.py": "# audit\n",
        "src/metaheuristic_lab/algorithm_studio.py": "# studio\n",
        "src/metaheuristic_lab/operators.py": "# operators\n",
        "src/metaheuristic_lab/algorithms/expanded.py": "# expanded\n",
        "src/metaheuristic_lab/stop.py": "# stop\n",
        "apps/web/src/components/AlgorithmStudio.tsx": "// studio\n",
        "morp-start-windows.bat": "@echo off\n",
        "morp-start-macos.command": "#!/bin/sh\n",
        "morp-start-linux.sh": "#!/bin/sh\n",
        "morp-stop-windows.bat": "@echo off\n",
        "morp-stop-macos.command": "#!/bin/sh\n",
        "morp-stop-linux.sh": "#!/bin/sh\n",
        "Run PySOA Reproduction.bat": "@echo off\n",
        "Run PySOA Reproduction.command": "#!/bin/sh\n",
        "run_pysoa_reproduction.sh": "#!/bin/sh\n",
        "src/metaheuristic_lab/secret.py": "SAFE = True\n",
    }
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def test_release_package_is_reproducible_and_has_sha256_sidecar(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    first = package_project(project, tmp_path / "first.zip")
    second = package_project(project, tmp_path / "second.zip")
    assert first["status"] == "passed"
    assert first["sha256"] == second["sha256"]
    assert validate_archive(tmp_path / "first.zip", expected_version="1.1.0")["status"] == "passed"
    assert (tmp_path / "first.zip.sha256").is_file()


def test_release_packager_rejects_private_key_material(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    marker = "-----BEGIN " + "PRIVATE KEY-----"
    (project / "private.pem").write_text(
        marker + "\\nnot-a-real-key\\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="secret-like"):
        package_project(project, tmp_path / "unsafe.zip")


def test_archive_validator_rejects_path_traversal(tmp_path):
    archive = tmp_path / "traversal.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("../outside.txt", "unsafe")
    with pytest.raises(ValueError, match="unsafe archive member"):
        validate_archive(archive)


def test_archive_validator_rejects_secret_like_files(tmp_path):
    archive = tmp_path / "secret.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("MORP/id_rsa", "not a real key")
    with pytest.raises(ValueError, match="secret-like filename"):
        validate_archive(archive)



def test_release_packager_rejects_recognized_credential_tokens(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    token = "AKIA" + "ABCDEFGHIJKLMNOP"
    (project / "config.py").write_text(
        f'AWS_ACCESS_KEY = "{token}"\\n', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="credential token"):
        package_project(project, tmp_path / "token.zip")


def test_archive_validator_rejects_symlink_members(tmp_path):
    import stat

    archive = tmp_path / "symlink.zip"
    info = zipfile.ZipInfo("MORP/link")
    info.create_system = 3
    info.external_attr = (stat.S_IFLNK | 0o777) << 16
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr(info, "target.txt")
    with pytest.raises(ValueError, match="symlink"):
        validate_archive(archive)



def test_archive_validator_rejects_case_insensitive_path_collisions(tmp_path):
    archive = tmp_path / "case-collision.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("MORP/README.md", "one")
        handle.writestr("MORP/readme.md", "two")
    with pytest.raises(ValueError, match="case-insensitive"):
        validate_archive(archive)



def test_release_packager_rejects_source_symlinks(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    target = project / "README.md"
    link = project / "readme-link"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation is not supported on this platform")
    with pytest.raises(ValueError, match="symlink"):
        package_project(project, tmp_path / "symlink.zip")



def test_release_packager_rejects_pgp_private_key_block(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    marker = "-----BEGIN " + "PGP PRIVATE KEY BLOCK-----"
    (project / "key.asc").write_text(marker, encoding="utf-8")
    with pytest.raises(ValueError, match="private-key"):
        package_project(project, tmp_path / "pgp.zip")


def test_release_packager_excludes_typescript_incremental_build_cache(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    cache = project / "apps/web/tsconfig.tsbuildinfo"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text("temporary compiler cache", encoding="utf-8")
    archive_path = tmp_path / "release.zip"
    package_project(project, archive_path)
    with zipfile.ZipFile(archive_path) as archive:
        assert "MORP/apps/web/tsconfig.tsbuildinfo" not in archive.namelist()


def test_release_package_preserves_executable_launcher_permissions(tmp_path):
    import os
    import stat

    project = _minimal_project(tmp_path / "MORP")
    launchers = ["start_morp.sh", "morp-start-linux.sh", "morp-start-macos.command", "Start MORP.command"]
    for name in launchers:
        launcher = project / name
        launcher.write_text("#!/bin/sh\necho MORP\n", encoding="utf-8")
        launcher.chmod(0o755)
    archive_path = tmp_path / "release.zip"
    package_project(project, archive_path)

    with zipfile.ZipFile(archive_path) as archive:
        for name in launchers:
            info = archive.getinfo(f"MORP/{name}")
            mode = (info.external_attr >> 16) & 0o777
            assert mode == 0o755


def test_release_packager_excludes_pytest_and_bytecode_caches(tmp_path):
    project = _minimal_project(tmp_path / "MORP")
    pytest_cache = project / ".pytest_cache" / "v" / "cache" / "nodeids"
    bytecode_cache = project / "src/metaheuristic_lab/__pycache__/module.cpython-310.pyc"
    pytest_cache.parent.mkdir(parents=True, exist_ok=True)
    bytecode_cache.parent.mkdir(parents=True, exist_ok=True)
    pytest_cache.write_text("temporary test cache", encoding="utf-8")
    bytecode_cache.write_bytes(b"bytecode")
    archive_path = tmp_path / "release.zip"
    package_project(project, archive_path)
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        assert not any(".pytest_cache" in name for name in names)
        assert not any("__pycache__" in name for name in names)
