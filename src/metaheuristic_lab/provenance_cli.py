# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-8755B8453A28734A

from __future__ import annotations

import argparse
import getpass
import json
import sys
from pathlib import Path

from metaheuristic_lab.provenance import (
    generate_signing_keypair,
    sign_manifest,
    verify_manifest,
    write_manifest,
)


def _password(prompt: str) -> str | None:
    first = getpass.getpass(prompt)
    if not first:
        return None
    second = getpass.getpass("Confirm passphrase: ")
    if first != second:
        raise ValueError("Passphrases do not match")
    return first


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="morp-provenance",
        description="Create, sign and verify MORP provenance manifests.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="Hash files beneath a directory and write provenance.json")
    create.add_argument("root", nargs="?", default=".")
    create.add_argument("--type", default="directory_snapshot", dest="artifact_type")
    create.add_argument("--signing-key", help="Optional Ed25519 private key PEM")
    create.add_argument("--output", help="Manifest output path (default: ROOT/provenance.json)")

    verify = commands.add_parser("verify", help="Verify file hashes and an optional detached signature")
    verify.add_argument("root", nargs="?", default=".")
    verify.add_argument("--trusted-public-key", help="Public key that must match the signer")
    verify.add_argument("--manifest", help="Manifest path (default: ROOT/provenance.json)")

    sign = commands.add_parser("sign", help="Sign an existing provenance.json with Ed25519")
    sign.add_argument("root", nargs="?", default=".")
    sign.add_argument("--private-key", required=True)
    sign.add_argument("--manifest", help="Manifest path (default: ROOT/provenance.json)")
    sign.add_argument("--signature", help="Detached signature output path (default: ROOT/provenance.sig.json)")

    keygen = commands.add_parser("keygen", help="Generate an Ed25519 signing keypair")
    keygen.add_argument("--private-key", default="morp-signing-private.pem")
    keygen.add_argument("--public-key", default="morp-signing-public.pem")
    keygen.add_argument("--no-passphrase", action="store_true", help="Do not encrypt the private key")
    keygen.add_argument("--force", action="store_true", help="Overwrite existing key files")

    args = parser.parse_args()
    try:
        if args.command == "create":
            manifest = write_manifest(
                args.root,
                artifact_type=args.artifact_type,
                output_path=args.output,
            )
            if args.signing_key:
                password = getpass.getpass("Private-key passphrase (leave blank if unencrypted): ")
                sign_manifest(args.root, args.signing_key, passphrase=password or None, manifest_path=args.output)
            print(json.dumps({
                "status": "created",
                "manifest": args.output or str(Path(args.root).resolve() / "provenance.json"),
                "file_count": manifest["artifact"]["file_count"],
                "merkle_root": manifest["artifact"]["merkle_root"],
                "signed": bool(args.signing_key),
            }, indent=2))
            return 0

        if args.command == "sign":
            password = getpass.getpass("Private-key passphrase (leave blank if unencrypted): ")
            signature = sign_manifest(
                args.root,
                args.private_key,
                passphrase=password or None,
                manifest_path=args.manifest,
                signature_path=args.signature,
            )
            print(json.dumps({"status": "signed", "key_id": signature["key_id_sha256"]}, indent=2))
            return 0

        if args.command == "verify":
            result = verify_manifest(
                args.root,
                manifest_path=args.manifest,
                trusted_public_key=args.trusted_public_key,
            )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            signature_ok = not result.get("signature_present") or result.get("signature_valid") is True
            identity_ok = result.get("identity_trusted") is not False
            return 0 if result.get("integrity_valid") and signature_ok and identity_ok else 1

        if args.command == "keygen":
            password = None if args.no_passphrase else _password("New private-key passphrase (blank for unencrypted): ")
            result = generate_signing_keypair(
                args.private_key,
                args.public_key,
                passphrase=password,
                overwrite=args.force,
            )
            print(json.dumps({"status": "created", **result}, indent=2))
            print("IMPORTANT: keep the private key offline and never commit it to Git.")
            return 0
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
