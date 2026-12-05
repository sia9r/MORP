<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-21FB6F64515DC1C1
-->

# MORP v0.8.0 — ProofMark & Research Report Studio

## Scope

v0.8.0 adds a first operational report-generation workflow to MORP. A completed experiment with a valid v0.7+ source provenance manifest can be converted into a print-ready PDF and a separate integrity package.

## Generated files

A report package contains:

- `report.pdf` — report with a low-opacity diagonal watermark, report-ID footer and QR code.
- `report.proof.json` — report ID, source experiment Merkle root, source manifest digest, final PDF digest and QR digest.
- `report.qr.png` — QR code carrying a compact `MORP-PROOF-V1` payload.
- `provenance.json` — SHA-256 and Merkle manifest for the report package.
- `provenance.sig.json` — optional detached Ed25519 signature when generated with a private key.

## Web workflow

1. Run and complete an experiment in Experiment Studio.
2. Open **Reports** in the sidebar.
3. Select **Generate PDF** for a completed experiment.
4. Download the PDF, proof sidecar and QR image.
5. Select **Verify** to re-check the report package.

The API exposes:

- `GET /api/v1/reports/jobs`
- `POST /api/v1/reports/jobs/{job_id}/generate`
- `GET /api/v1/reports/jobs/{job_id}/verify`
- `GET /api/v1/reports/jobs/{job_id}/files/{filename}`

Reports are stored under `results_reports/<job_id>/`, outside the source experiment directory. This avoids changing the original experiment manifest when a report is generated.

## Command line

Generate a report:

```bash
morp-report generate \
  --experiment-dir results/experiment_012345abcdef \
  --output-dir results_reports/experiment_012345abcdef \
  --project-root .
```

Verify the report package:

```bash
morp-report verify --report-dir results_reports/experiment_012345abcdef
```

Generate and sign the report package with an existing Ed25519 private key:

```bash
# Set the passphrase in the environment, not on the command line.
export MORP_SIGNING_PASSPHRASE="your-local-secret"
morp-report generate \
  --experiment-dir results/experiment_012345abcdef \
  --output-dir results_reports/experiment_012345abcdef \
  --project-root . \
  --private-key .morp/keys/signing-private.pem
```

On PowerShell, set the environment variable with:

```powershell
$env:MORP_SIGNING_PASSPHRASE = "your-local-secret"
```

Apply a ProofMark to an existing PNG or JPEG chart:

```bash
morp-report watermark-image \
  --input chart.png \
  --output chart_morp.png \
  --report-id MORP-RPT-EXAMPLE \
  --source-merkle-root <64-character-source-merkle-root>
```

## Verification semantics

- `integrity_verified` means the PDF digest, QR digest and report-folder manifest agree with the stored proof files.
- `signed_and_verified` additionally means a detached Ed25519 signature verifies and the supplied public key matches the signature key. To establish publisher identity, the public key must itself be trusted through an independent channel.
- `integrity_failed` means at least one digest or manifest check failed.
- `proof_missing` means the report proof sidecar is absent.

A report generated from an experiment is refused if the source experiment manifest fails verification.

## Watermark limitations

The PDF contains a visible diagonal overlay and a report-ID footer. The QR payload and PDF metadata provide additional attribution and lookup context. PNG output can contain a non-rendered `MORP-ProofMark` metadata chunk; JPEG output stores a corresponding EXIF UserComment marker. Image watermarking can also add a subtle repeated visible mark.

These markers are not impossible to remove. Image metadata can be stripped, visible marks can be cropped or edited, and a QR code can be replaced. The cryptographic proof package is the integrity mechanism; preserve a trusted copy of its proof or signed manifest separately. Hashes and watermarks do not, by themselves, establish legal ownership.

## Current limitations

- PDF generation currently summarizes the archived `summary.csv` and experiment protocol; it does not yet embed every convergence plot or the full analytics narrative.
- PAdES/PDF digital signatures and C2PA Content Credentials are not implemented in this release.
- The report QR is an offline-verifiable payload, not a hosted online verification service.
- PDF/A archival conformance is not claimed.
- The image watermark utility currently supports PNG and JPEG.
