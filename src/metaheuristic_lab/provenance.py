# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ECB4F5BD05057F54

from __future__ import annotations

import base64
import hashlib
import json
import fnmatch
import mimetypes
import os
import platform
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MANIFEST_NAME = "provenance.json"
SIGNATURE_NAME = "provenance.sig.json"
SCHEMA_VERSION = "1.0"
DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "results",
    "results_reports",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".tox",
    ".nox",
    ".morp",
}
DEFAULT_EXCLUDED_FILES = {MANIFEST_NAME, SIGNATURE_NAME, "job_status.json"}
DEFAULT_EXCLUDED_PATTERNS = ("*private*.pem", "*.key", "*.p12", ".env")


def canonical_json_bytes(value: Any) -> bytes:
    """Return deterministic UTF-8 JSON bytes suitable for hashing/signing."""
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def merkle_root(entries: list[dict[str, Any]]) -> str:
    """Build a path-bound, domain-separated SHA-256 Merkle root."""
    leaves = []
    for entry in sorted(entries, key=lambda item: item["path"]):
        leaf_payload = (
            b"MORP:LEAF:V1\0"
            + entry["path"].encode("utf-8")
            + b"\0"
            + entry.get("kind", "file").encode("ascii")
            + b"\0"
            + bytes.fromhex(entry["sha256"])
        )
        leaves.append(hashlib.sha256(leaf_payload).digest())
    if not leaves:
        return hashlib.sha256(b"MORP:EMPTY:V1\0").hexdigest()
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [
            hashlib.sha256(b"MORP:NODE:V1\0" + leaves[index] + leaves[index + 1]).digest()
            for index in range(0, len(leaves), 2)
        ]
    return leaves[0].hex()


def read_project_metadata(root: Path) -> dict[str, Any]:
    config_path = root / "configs" / "project.json"
    if config_path.is_file():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            return {
                "name": str(data.get("name", "MORP")),
                "author": str(data.get("author", "Unknown")),
                "version": str(data.get("version", "unknown")),
                "license": str(data.get("license", "Apache-2.0")),
                "repository_url": data.get("repository_url"),
            }
        except (OSError, json.JSONDecodeError):
            pass
    return {"name": "MORP", "author": "Unknown", "version": "unknown", "license": "Apache-2.0"}




def _file_id(path: Path, relative_path: str, *, is_symlink: bool = False) -> str:
    if not is_symlink:
        try:
            head = path.read_bytes()[:2048].decode("utf-8", errors="ignore")
            match = re.search(r"MORP-File-ID:\s*(MORP-FILE-[A-F0-9]+)", head)
            if match:
                return match.group(1)
        except OSError:
            pass
    digest = hashlib.sha256(("MORP:v1:" + relative_path).encode("utf-8")).hexdigest()[:16]
    return f"MORP-FILE-{digest.upper()}"


def _git_commit(root: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=3,
        )
        value = result.stdout.strip()
        return value or None
    except (OSError, subprocess.SubprocessError):
        return None


def _iter_files(
    root: Path,
    *,
    excluded_dirs: set[str] | None = None,
    excluded_files: set[str] | None = None,
    excluded_patterns: tuple[str, ...] | None = None,
) -> list[Path]:
    excluded_dirs = DEFAULT_EXCLUDED_DIRS if excluded_dirs is None else excluded_dirs
    excluded_files = DEFAULT_EXCLUDED_FILES if excluded_files is None else excluded_files
    excluded_patterns = DEFAULT_EXCLUDED_PATTERNS if excluded_patterns is None else excluded_patterns
    found: list[Path] = []
    for current, dirs, filenames in os.walk(root, followlinks=False):
        current_path = Path(current)
        symlink_directories = [
            current_path / directory
            for directory in dirs
            if directory not in excluded_dirs and (current_path / directory).is_symlink()
        ]
        found.extend(symlink_directories)
        dirs[:] = sorted(
            directory
            for directory in dirs
            if directory not in excluded_dirs
            and not (current_path / directory).is_symlink()
        )
        for filename in sorted(filenames):
            path = current_path / filename
            if filename in excluded_files:
                continue
            if any(fnmatch.fnmatch(filename.lower(), pattern.lower()) for pattern in excluded_patterns):
                continue
            if path.is_symlink() or path.is_file():
                found.append(path)
    return sorted(found, key=lambda path: path.relative_to(root).as_posix())


def build_manifest(
    root: str | Path,
    *,
    artifact_type: str = "directory_snapshot",
    project_metadata: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
    excluded_dirs: set[str] | None = None,
    excluded_files: set[str] | None = None,
    excluded_patterns: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Create an unsigned provenance manifest for files beneath ``root``.

    The manifest deliberately excludes itself and its detached signature. A hash
    proves content integrity relative to this manifest; a trusted digital
    signature is required to authenticate who issued the manifest.
    """
    base = Path(root).resolve()
    if not base.is_dir():
        raise ValueError(f"provenance root is not a directory: {base}")

    files = _iter_files(
        base,
        excluded_dirs=excluded_dirs,
        excluded_files=excluded_files,
        excluded_patterns=excluded_patterns,
    )
    entries: list[dict[str, Any]] = []
    for path in files:
        relative = path.relative_to(base).as_posix()
        if path.is_symlink():
            target = os.readlink(path).encode("utf-8")
            entry = {
                "path": relative,
                "file_id": _file_id(path, relative, is_symlink=True),
                "kind": "symlink",
                "size_bytes": len(target),
                "sha256": hashlib.sha256(target).hexdigest(),
                "media_type": "inode/symlink",
            }
        else:
            stat = path.stat()
            entry = {
                "path": relative,
                "file_id": _file_id(path, relative),
                "kind": "file",
                "size_bytes": stat.st_size,
                "sha256": sha256_file(path),
                "media_type": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
            }
        entries.append(entry)

    metadata = project_metadata or read_project_metadata(base)
    root_hash = merkle_root(entries)
    return {
        "schema": "morp.provenance",
        "schema_version": SCHEMA_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "project": metadata,
        "artifact": {
            "type": artifact_type,
            "file_count": len(entries),
            "total_size_bytes": sum(item["size_bytes"] for item in entries),
            "hash_algorithm": "SHA-256",
            "merkle_algorithm": "MORP-MERKLE-SHA256-V1",
            "merkle_root": root_hash,
            "content_id": f"sha256-merkle:{root_hash}",
        },
        "context": context or {},
        "source": {
            "git_commit": _git_commit(base),
            "python_version": platform.python_version(),
            "platform": platform.platform(),
        },
        "policy": {
            "excluded_directories": sorted(DEFAULT_EXCLUDED_DIRS if excluded_dirs is None else excluded_dirs),
            "excluded_files": sorted(DEFAULT_EXCLUDED_FILES if excluded_files is None else excluded_files),
            "excluded_patterns": list(DEFAULT_EXCLUDED_PATTERNS if excluded_patterns is None else excluded_patterns),
            "symlinks": "recorded-without-following-target",
        },
        "files": entries,
    }


def write_manifest(
    root: str | Path,
    *,
    artifact_type: str = "directory_snapshot",
    output_path: str | Path | None = None,
    project_metadata: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
    excluded_files: set[str] | None = None,
    excluded_patterns: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    base = Path(root).resolve()
    manifest = build_manifest(
        base,
        artifact_type=artifact_type,
        project_metadata=project_metadata,
        context=context,
        excluded_files=excluded_files,
        excluded_patterns=excluded_patterns,
    )
    destination = Path(output_path).resolve() if output_path else base / MANIFEST_NAME
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def _load_public_key_from_pem(pem: bytes):
    try:
        from cryptography.hazmat.primitives import serialization
    except ImportError as exc:  # pragma: no cover - optional dependency path
        raise RuntimeError("Digital signatures require the optional 'cryptography' package") from exc
    return serialization.load_pem_public_key(pem)


def _public_key_fingerprint(public_key) -> tuple[str, str]:
    from cryptography.hazmat.primitives import serialization

    raw = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(raw).hexdigest(), base64.b64encode(
        public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    ).decode("ascii")


def generate_signing_keypair(
    private_key_path: str | Path,
    public_key_path: str | Path,
    *,
    passphrase: str | None = None,
    overwrite: bool = False,
) -> dict[str, str]:
    """Generate an Ed25519 keypair. Private key encryption is enabled by default when passphrase is supplied."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError as exc:  # pragma: no cover - optional dependency path
        raise RuntimeError("Key generation requires: pip install 'morp[signing]'") from exc

    private_path = Path(private_key_path).expanduser().resolve()
    public_path = Path(public_key_path).expanduser().resolve()
    if not overwrite and (private_path.exists() or public_path.exists()):
        raise FileExistsError("A key file already exists; choose new paths or pass overwrite=True")
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)

    private_key = Ed25519PrivateKey.generate()
    encryption = (
        serialization.BestAvailableEncryption(passphrase.encode("utf-8"))
        if passphrase
        else serialization.NoEncryption()
    )
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=encryption,
    )
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_path.write_bytes(private_bytes)
    public_path.write_bytes(public_bytes)
    try:
        private_path.chmod(0o600)
    except OSError:
        pass
    fingerprint, _ = _public_key_fingerprint(private_key.public_key())
    return {"private_key": str(private_path), "public_key": str(public_path), "key_id": fingerprint}


def sign_manifest(
    root: str | Path,
    private_key_path: str | Path,
    *,
    passphrase: str | None = None,
    manifest_path: str | Path | None = None,
    signature_path: str | Path | None = None,
) -> dict[str, Any]:
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError as exc:  # pragma: no cover - optional dependency path
        raise RuntimeError("Digital signatures require: pip install 'morp[signing]'") from exc

    base = Path(root).resolve()
    manifest_file = Path(manifest_path).resolve() if manifest_path else base / MANIFEST_NAME
    if not manifest_file.is_file():
        raise FileNotFoundError(f"manifest not found: {manifest_file}")
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    password = passphrase.encode("utf-8") if passphrase is not None else None
    private_key = serialization.load_pem_private_key(
        Path(private_key_path).expanduser().read_bytes(), password=password
    )
    if not isinstance(private_key, Ed25519PrivateKey):
        raise ValueError("Only Ed25519 private keys are supported")
    signature = private_key.sign(canonical_json_bytes(manifest))
    key_id, public_pem_b64 = _public_key_fingerprint(private_key.public_key())
    payload = {
        "schema": "morp.provenance-signature",
        "schema_version": SCHEMA_VERSION,
        "algorithm": "Ed25519",
        "key_id_sha256": key_id,
        "public_key_pem_base64": public_pem_b64,
        "signature_base64": base64.b64encode(signature).decode("ascii"),
        "signed_manifest_sha256": hashlib.sha256(canonical_json_bytes(manifest)).hexdigest(),
    }
    destination = Path(signature_path).resolve() if signature_path else base / SIGNATURE_NAME
    destination.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def verify_manifest(
    root: str | Path,
    *,
    manifest_path: str | Path | None = None,
    trusted_public_key: str | Path | None = None,
) -> dict[str, Any]:
    base = Path(root).resolve()
    manifest_file = Path(manifest_path).resolve() if manifest_path else base / MANIFEST_NAME
    if not manifest_file.is_file():
        return {
            "status": "manifest_missing",
            "integrity_valid": False,
            "manifest_present": False,
            "files_checked": 0,
            "changed_files": [],
            "missing_files": [],
            "unexpected_files": [],
            "signature_present": False,
            "signature_valid": None,
            "identity_trusted": None,
            "merkle_root": None,
        }

    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest.get("schema") != "morp.provenance" or manifest.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported provenance manifest schema")
        expected_entries = manifest["files"]
        expected_path_list = [entry["path"] for entry in expected_entries]
        expected_paths = set(expected_path_list)
        artifact = manifest["artifact"]
        structure_valid = (
            len(expected_paths) == len(expected_path_list)
            and artifact.get("file_count") == len(expected_entries)
            and artifact.get("total_size_bytes") == sum(int(entry["size_bytes"]) for entry in expected_entries)
            and artifact.get("content_id") == f"sha256-merkle:{artifact.get('merkle_root')}"
        )
        exclusions = set(manifest.get("policy", {}).get("excluded_directories", DEFAULT_EXCLUDED_DIRS))
        current = build_manifest(
            base,
            artifact_type=manifest.get("artifact", {}).get("type", "directory_snapshot"),
            project_metadata=manifest.get("project", {}),
            excluded_dirs=exclusions,
            excluded_files=set(manifest.get("policy", {}).get("excluded_files", DEFAULT_EXCLUDED_FILES)),
            excluded_patterns=tuple(manifest.get("policy", {}).get("excluded_patterns", DEFAULT_EXCLUDED_PATTERNS)),
        )
        current_by_path = {entry["path"]: entry for entry in current["files"]}
        expected_by_path = {entry["path"]: entry for entry in expected_entries}
        missing = sorted(expected_paths - set(current_by_path))
        unexpected = sorted(set(current_by_path) - expected_paths)
        changed = sorted(
            path
            for path in expected_paths & set(current_by_path)
            if expected_by_path[path]["sha256"] != current_by_path[path]["sha256"]
            or expected_by_path[path]["size_bytes"] != current_by_path[path]["size_bytes"]
            or expected_by_path[path].get("kind", "file") != current_by_path[path].get("kind", "file")
            or expected_by_path[path].get("file_id") != current_by_path[path].get("file_id")
        )
        manifest_root_valid = merkle_root(expected_entries) == artifact.get("merkle_root")
        integrity_valid = (
            not missing and not unexpected and not changed and manifest_root_valid and structure_valid
        )

        signature_file = base / SIGNATURE_NAME
        signature_present = signature_file.is_file()
        signature_valid: bool | None = None
        identity_trusted: bool | None = None
        signer_key_id: str | None = None
        signature_error: str | None = None
        if signature_present:
            try:
                from cryptography.hazmat.primitives import serialization
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

                signature_data = json.loads(signature_file.read_text(encoding="utf-8"))
                if signature_data.get("algorithm") != "Ed25519":
                    raise ValueError("unsupported signature algorithm")
                embedded_pem = base64.b64decode(signature_data["public_key_pem_base64"])
                embedded_key = _load_public_key_from_pem(embedded_pem)
                if not isinstance(embedded_key, Ed25519PublicKey):
                    raise ValueError("signature does not contain an Ed25519 public key")
                signer_key_id, _ = _public_key_fingerprint(embedded_key)
                signature_bytes = base64.b64decode(signature_data["signature_base64"])
                manifest_bytes = canonical_json_bytes(manifest)
                if hashlib.sha256(manifest_bytes).hexdigest() != signature_data.get("signed_manifest_sha256"):
                    raise ValueError("signature references a different manifest digest")
                embedded_key.verify(signature_bytes, manifest_bytes)
                signature_valid = True
                identity_trusted = None
                if trusted_public_key is not None:
                    trusted_key = serialization.load_pem_public_key(
                        Path(trusted_public_key).expanduser().read_bytes()
                    )
                    if not isinstance(trusted_key, Ed25519PublicKey):
                        raise ValueError("trusted public key is not Ed25519")
                    trusted_key_id, _ = _public_key_fingerprint(trusted_key)
                    identity_trusted = trusted_key_id == signer_key_id
                    if not identity_trusted:
                        signature_error = "signature is valid, but signer does not match the trusted public key"
            except ImportError:
                signature_error = "cryptography package is required to verify the signature"
            except Exception as exc:  # malformed signature or cryptographic failure
                signature_valid = False
                identity_trusted = False
                signature_error = f"{type(exc).__name__}: {exc}"

        if not integrity_valid:
            status = "integrity_failed"
        elif signature_present and signature_valid is False:
            status = "signature_invalid"
        elif signature_present and trusted_public_key is not None and not identity_trusted:
            status = "signer_untrusted"
        elif signature_present and signature_valid is True and trusted_public_key is None:
            status = "signature_valid_identity_untrusted"
        elif signature_present and signature_valid is True:
            status = "signed_and_verified"
        elif signature_present:
            status = "signature_unverified"
        else:
            status = "integrity_verified_unsigned"

        return {
            "status": status,
            "integrity_valid": integrity_valid,
            "manifest_present": True,
            "files_checked": len(current["files"]),
            "expected_files": len(expected_entries),
            "changed_files": changed,
            "missing_files": missing,
            "unexpected_files": unexpected,
            "manifest_root_valid": manifest_root_valid,
            "manifest_structure_valid": structure_valid,
            "merkle_root": artifact.get("merkle_root"),
            "content_id": manifest.get("artifact", {}).get("content_id"),
            "signature_present": signature_present,
            "signature_valid": signature_valid,
            "identity_trusted": identity_trusted,
            "signer_key_id": signer_key_id,
            "signature_error": signature_error,
            "manifest": manifest,
        }
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        return {
            "status": "manifest_invalid",
            "integrity_valid": False,
            "manifest_present": True,
            "files_checked": 0,
            "changed_files": [],
            "missing_files": [],
            "unexpected_files": [],
            "signature_present": (base / SIGNATURE_NAME).is_file(),
            "signature_valid": None,
            "identity_trusted": None,
            "merkle_root": None,
            "error": f"{type(exc).__name__}: {exc}",
        }
