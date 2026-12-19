# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-RELEASE-PACKAGER-0120

from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath


EXCLUDED_DIRS = {
    ".git", ".pytest_cache", ".ruff_cache", ".mypy_cache", "__pycache__",
    ".venv", "venv", "node_modules", "dist", "build", "coverage", "artifacts",
    "results", "results_reports", "outputs", "user_data", "runtime", ".morp_runtime", ".tox", ".nox",
}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".log", ".tmp", ".tsbuildinfo"}
FORBIDDEN_NAMES = {
    ".env", ".env.local", ".env.production", "id_rsa", "id_ed25519",
    "credentials.json", "secrets.json", ".npmrc", ".pypirc", ".netrc",
    ".git-credentials", "credentials", "id_ecdsa",
}
FORBIDDEN_SUFFIXES = {
    ".pem", ".key", ".p12", ".pfx", ".keystore", ".token", ".credentials",
}
PRIVATE_KEY_MARKERS = tuple(
    b"-----BEGIN " + key_type + b"-----"
    for key_type in (
        b"PRIVATE KEY",
        b"RSA PRIVATE KEY",
        b"EC PRIVATE KEY",
        b"DSA PRIVATE KEY",
        b"ENCRYPTED PRIVATE KEY",
        b"OPENSSH PRIVATE KEY",
        b"PGP PRIVATE KEY BLOCK",
    )
)
SECRET_PATTERNS = (
    re.compile(rb"AKIA[0-9A-Z]{16}"),
    re.compile(rb"gh[pousr]_[A-Za-z0-9_]{30,}"),
    re.compile(rb"xox[baprs]-[A-Za-z0-9-]{10,}"),
)
REQUIRED_FILES = (
    "README.md", "README.fa.md", "LICENSE", "NOTICE", "SECURITY.md",
    "CITATION.cff", "pyproject.toml", "CHANGELOG.md",
    "docs/RELEASE_VALIDATION_V0.17.md",
    "docs/UNIVERSAL_EXPERIMENT_BUILDER_V0.17.md",
    "docs/RELEASE_VALIDATION_V0.18.md",
    "docs/RELEASE_VALIDATION_V0.19.md",
    "docs/WORKFLOW_LIBRARY_V0.19.md",
    "docs/PLUGIN_MANAGER_V0.20.md",
    "docs/RELEASE_VALIDATION_V0.20.md",
    "docs/UNIFIED_OPTIMIZATION_V1.0.md",
    "docs/RELEASE_VALIDATION_V1.0.md",
    "docs/RELEASE_VALIDATION_V1.1.md",
    "docs/RELEASE_VALIDATION_V1.6.md",
    "docs/research/pysoa_reproduction/README.fa.md",
    "docs/ALGORITHM_STUDIO_V1.1.md",
    "docs/ALGORITHM_CATALOG_V1.1.md",
    "docs/MATLAB_CONVERTER_SCOPE_V1.1.md",
    "docs/audits/v1.1/classical/release_audit.json",
    "docs/audits/v1.1/classical/release_audit.md",
    "docs/audits/v1.1/classical/provenance.json",
    "docs/audits/v1.0/classical/release_audit.json",
    "docs/audits/v1.0/classical/release_audit.md",
    "docs/audits/v1.0/classical/provenance.json",
    "docs/audits/v1.0/engineering/engineering_audit.json",
    "docs/audits/v1.0/engineering/engineering_audit.md",
    "docs/audits/v1.0/engineering/provenance.json",
    "docs/audits/v0.20/classical/release_audit.json",
    "docs/audits/v0.20/classical/release_audit.md",
    "docs/audits/v0.20/classical/provenance.json",
    "docs/audits/v0.20/engineering/engineering_audit.json",
    "docs/audits/v0.20/engineering/engineering_audit.md",
    "docs/audits/v0.20/engineering/provenance.json",
    "docs/audits/v0.19/classical/release_audit.json",
    "docs/audits/v0.19/classical/release_audit.md",
    "docs/audits/v0.19/classical/provenance.json",
    "docs/audits/v0.19/engineering/engineering_audit.json",
    "docs/audits/v0.19/engineering/engineering_audit.md",
    "docs/audits/v0.19/engineering/provenance.json",
    "docs/WORKSPACE_UI_UX_V0.18.md",
    "docs/audits/v0.18/classical/release_audit.json",
    "docs/audits/v0.18/classical/release_audit.md",
    "docs/audits/v0.18/classical/provenance.json",
    "docs/audits/v0.18/engineering/engineering_audit.json",
    "docs/audits/v0.18/engineering/engineering_audit.md",
    "docs/audits/v0.18/engineering/provenance.json",
    "docs/audits/v0.17/classical/release_audit.json",
    "docs/audits/v0.17/classical/release_audit.md",
    "docs/audits/v0.17/classical/provenance.json",
    "docs/audits/v0.17/engineering/engineering_audit.json",
    "docs/audits/v0.17/engineering/engineering_audit.md",
    "docs/audits/v0.17/engineering/provenance.json",
    "docs/RELEASE_VALIDATION_V0.16.md",
    "docs/CEC_MULTI_BENCHMARK_EXPLORER_V0.16.md",
    "docs/RELEASE_VALIDATION_V0.15.md",
    "docs/DYNAMIC_REGISTRY_FOUNDATION_V0.15.md",
    "docs/ENGINEERING_EXPANSION_V0.14.md",
    "docs/CEC_AND_ENGINEERING_V0.13.md",
    "docs/RELEASE_AUDIT_PROTOCOL_V0.12.md",
    "src/metaheuristic_lab/benchmarks/cec_audit.py",
    "src/metaheuristic_lab/metadata.py",
    "src/metaheuristic_lab/engineering/benchmark_audit.py",
    "src/metaheuristic_lab/engineering/catalog.json",
    "src/metaheuristic_lab/validation/release_audit.py",
    "src/metaheuristic_lab/algorithm_studio.py",
    "src/metaheuristic_lab/operators.py",
    "src/metaheuristic_lab/algorithms/expanded.py",
    "src/metaheuristic_lab/stop.py",
    "apps/web/src/components/AlgorithmStudio.tsx",
    "morp-start-windows.bat",
    "morp-start-macos.command",
    "morp-start-linux.sh",
    "morp-stop-windows.bat",
    "morp-stop-macos.command",
    "morp-stop-linux.sh",
    "Run PySOA Reproduction.bat",
    "Run PySOA Reproduction.command",
    "run_pysoa_reproduction.sh",
)


def _project_version(project_root: Path) -> str:
    text = (project_root / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"\s*$', text)
    if not match:
        raise ValueError("could not read project version from pyproject.toml")
    return match.group(1)


def _check_version_consistency(project_root: Path, version: str) -> None:
    checks = {
        "src/metaheuristic_lab/__init__.py": rf'__version__\s*=\s*"{re.escape(version)}"',
        "src/metaheuristic_lab/api.py": rf'version\s*=\s*"{re.escape(version)}"',
        "apps/web/package.json": rf'"version"\s*:\s*"{re.escape(version)}"',
        "configs/project.json": rf'"version"\s*:\s*"{re.escape(version)}"',
        "CITATION.cff": rf"(?m)^version:\s*{re.escape(version)}\s*$",
    }
    for relative, pattern in checks.items():
        path = project_root / relative
        if not path.is_file() or not re.search(pattern, path.read_text(encoding="utf-8")):
            raise ValueError(f"release version {version} is missing or inconsistent in {relative}")


def _is_excluded(relative: Path) -> bool:
    if any(
        part in EXCLUDED_DIRS or part.endswith(".egg-info")
        for part in relative.parts
    ):
        return True
    if relative.suffix.lower() in EXCLUDED_SUFFIXES or relative.name in {
        ".coverage", ".DS_Store",
    }:
        return True
    if relative.name in FORBIDDEN_NAMES or relative.suffix.lower() in FORBIDDEN_SUFFIXES:
        return True
    if relative.name.startswith(".env."):
        return True
    return False


def _collect_files(project_root: Path) -> list[Path]:
    files: list[Path] = []
    for path in project_root.rglob("*"):
        relative = path.relative_to(project_root)
        if path.is_symlink():
            raise ValueError(f"release source contains a symlink: {relative.as_posix()}")
        if path.is_dir():
            continue
        if (
            relative.name in FORBIDDEN_NAMES
            or relative.suffix.lower() in FORBIDDEN_SUFFIXES
            or relative.name.startswith(".env.")
        ):
            raise ValueError(f"release source contains a secret-like file: {relative.as_posix()}")
        if _is_excluded(relative):
            continue
        payload = path.read_bytes()
        if any(marker in payload for marker in PRIVATE_KEY_MARKERS):
            raise ValueError(f"release source contains a private-key marker: {relative.as_posix()}")
        if any(pattern.search(payload) for pattern in SECRET_PATTERNS):
            raise ValueError(
                "release source contains a recognized credential token: "
                f"{relative.as_posix()}"
            )
        files.append(path)
    return sorted(files, key=lambda item: item.relative_to(project_root).as_posix())


def validate_archive(archive_path: str | Path, *, expected_version: str | None = None) -> dict:
    path = Path(archive_path)
    with zipfile.ZipFile(path, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"ZIP CRC check failed for {bad_member}")
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise ValueError("archive contains duplicate member paths")
        if len({name.casefold() for name in names}) != len(names):
            raise ValueError("archive contains case-insensitive path collisions")
        if not names:
            raise ValueError("archive is empty")
        for info in infos:
            name = info.filename
            member = PurePosixPath(name)
            if (
                member.is_absolute() or ".." in member.parts or "\\" in name
                or (member.parts and ":" in member.parts[0])
            ):
                raise ValueError(f"unsafe archive member path: {name}")
            if stat.S_ISLNK(info.external_attr >> 16):
                raise ValueError(f"archive contains a symlink member: {name}")
            if any(part in EXCLUDED_DIRS for part in member.parts):
                raise ValueError(f"archive contains excluded build/cache path: {name}")
            if (
                member.name in FORBIDDEN_NAMES
                or member.suffix.lower() in FORBIDDEN_SUFFIXES
                or member.name.startswith(".env.")
            ):
                raise ValueError(f"archive contains a secret-like filename: {name}")
            data = archive.read(name)
            if any(marker in data for marker in PRIVATE_KEY_MARKERS):
                raise ValueError(f"archive contains private-key material: {name}")
            if any(pattern.search(data) for pattern in SECRET_PATTERNS):
                raise ValueError(f"archive contains a recognized credential token: {name}")
        version_candidates = [
            name for name in names if name.endswith("/pyproject.toml") or name == "pyproject.toml"
        ]
        if len(version_candidates) != 1:
            raise ValueError("archive must contain exactly one pyproject.toml")
        project_prefix = version_candidates[0].removesuffix("pyproject.toml")
        project_text = archive.read(version_candidates[0]).decode("utf-8")
        match = re.search(r'(?m)^version\s*=\s*"([^"]+)"\s*$', project_text)
        if not match:
            raise ValueError("archive pyproject.toml has no project version")
        version = match.group(1)
        if expected_version and version != expected_version:
            raise ValueError(
                f"archive version {version} does not match expected {expected_version}"
            )
        for required in REQUIRED_FILES:
            member_name = project_prefix + required
            if member_name not in names:
                raise ValueError(f"archive is missing required release file: {required}")
        return {"status": "passed", "version": version, "file_count": len(names),
                "uncompressed_bytes": sum(info.file_size for info in infos)}


def package_project(
    project_root: str | Path,
    output_path: str | Path,
    *,
    source_date_epoch: int = 315532800,
) -> dict:
    root = Path(project_root).resolve()
    output = Path(output_path).resolve()
    if not root.is_dir():
        raise ValueError(f"project root does not exist: {root}")
    version = _project_version(root)
    _check_version_consistency(root, version)
    for required in REQUIRED_FILES:
        if not (root / required).is_file():
            raise ValueError(f"project is missing required release file: {required}")
    files = _collect_files(root)
    if not files:
        raise ValueError("project has no packageable files")
    output.parent.mkdir(parents=True, exist_ok=True)
    prefix = root.name
    timestamp = max(315532800, int(source_date_epoch))
    import time
    date_time = time.gmtime(timestamp)[:6]
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            relative = path.relative_to(root).as_posix()
            member = f"{prefix}/{relative}"
            info = zipfile.ZipInfo(member, date_time=date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            file_mode = stat.S_IMODE(path.stat().st_mode)
            info.external_attr = (stat.S_IFREG | file_mode) << 16
            archive.writestr(
                info,
                path.read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )
    verification = validate_archive(output, expected_version=version)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    checksum_path = Path(str(output) + ".sha256")
    checksum_path.write_text(f"{digest}  {output.name}\n", encoding="utf-8")
    return {
        "status": "passed",
        "version": version,
        "archive": str(output),
        "sha256_file": str(checksum_path),
        "sha256": digest,
        "size_bytes": output.stat().st_size,
        **verification,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build and validate a reproducible MORP release ZIP."
    )
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--source-date-epoch", type=int, default=315532800)
    args = parser.parse_args()
    version = _project_version(args.project_root)
    output = args.output or Path(f"MORP_v{version}_Release.zip")
    result = package_project(
        args.project_root, output, source_date_epoch=args.source_date_epoch
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
