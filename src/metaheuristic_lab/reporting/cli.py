# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-63F8D9AE992CAC5E

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from metaheuristic_lab.reporting.proofmark import (
    apply_image_proofmark,
    generate_research_report,
    verify_research_report,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="morp-report",
        description="Generate, watermark and verify MORP research report artifacts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="Generate a watermarked PDF report")
    generate.add_argument("--experiment-dir", required=True, type=Path)
    generate.add_argument("--output-dir", required=True, type=Path)
    generate.add_argument("--project-root", type=Path)
    generate.add_argument("--private-key", type=Path)
    generate.add_argument(
        "--passphrase-env",
        default="MORP_SIGNING_PASSPHRASE",
        help="Environment variable containing the key passphrase (never pass secrets as CLI text)",
    )

    verify = subparsers.add_parser("verify", help="Verify a report folder")
    verify.add_argument("--report-dir", required=True, type=Path)
    verify.add_argument("--trusted-public-key", type=Path)

    watermark = subparsers.add_parser("watermark-image", help="Add MORP ProofMark to a PNG/JPEG")
    watermark.add_argument("--input", required=True, type=Path)
    watermark.add_argument("--output", required=True, type=Path)
    watermark.add_argument("--report-id", required=True)
    watermark.add_argument("--source-merkle-root", required=True)
    watermark.add_argument("--no-visible-mark", action="store_true")

    args = parser.parse_args()
    if args.command == "generate":
        result = generate_research_report(
            args.experiment_dir,
            args.output_dir,
            project_root=args.project_root,
            private_key_path=args.private_key,
            passphrase=os.environ.get(args.passphrase_env) if args.private_key else None,
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    if args.command == "verify":
        result = verify_research_report(
            args.report_dir,
            trusted_public_key=args.trusted_public_key,
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("integrity_valid") else 2
    if args.command == "watermark-image":
        result = apply_image_proofmark(
            args.input,
            args.output,
            report_id=args.report_id,
            source_merkle_root=args.source_merkle_root,
            visible=not args.no_visible_mark,
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
