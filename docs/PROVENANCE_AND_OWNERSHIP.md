<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-2D27248BE12F1125
-->

# MORP Provenance & Ownership (v0.7.0)

MORP v0.7.0 introduces file-level license metadata and cryptographic integrity manifests for experiment artifacts. The purpose is to make attribution easier to preserve and copying or modification easier to detect.

## What is recorded

- Project name, author handle, version and declared license.
- UTC manifest creation time and available Git commit identifier.
- Relative path, deterministic `MORP-File-ID`, byte size, media type and SHA-256 digest for every included file.
- Comment-capable source/document files also carry their stable `MORP-File-ID` in the header; JSON and other non-commentable files receive a path-derived ID in the manifest and REUSE fallback coverage.
- A path-bound Merkle root (`MORP-MERKLE-SHA256-V1`) summarizing the included files.
- Experiment context such as algorithm selections, benchmark selections, dimension, run count, evaluation budget and seed policy.

The experiment manifest is written as `provenance.json` beside `runs.csv`, `convergence.csv`, `summary.csv` and `experiment_config.json`. When Analytics creates `analytics.json` and `analysis_report.md`, an existing v0.7+ manifest is refreshed to include those derived outputs. Legacy folders without a manifest are not retroactively labelled as v0.7 artifacts.

`job_status.json`, `provenance.json` and `provenance.sig.json` are excluded from the file list: job status is mutable runtime bookkeeping, and a manifest/signature cannot hash itself without a circular dependency. Private-key patterns and environment files are also excluded. Symlinks are recorded by hashing their link target text; the verifier never follows the target. The exclusion policy is recorded in the manifest.

## Verify an experiment folder

```bash
morp-provenance verify path/to/experiment
```

The verifier reports changed, missing and unexpected files. A successful unsigned result means that the current folder matches the manifest; it does not prove who created that manifest.

## Create a project snapshot

```bash
morp-provenance create . --type source_release
morp-provenance verify .
```

Runtime folders such as `.git`, `.venv`, `node_modules`, `results`, caches and build outputs are excluded by default. The exclusion policy is included in the manifest.

## Optional Ed25519 signatures

Install the optional signing dependency:

```bash
python -m pip install -e ".[signing]"
```

Generate a keypair (the CLI prompts for a private-key passphrase):

```bash
morp-provenance keygen --private-key morp-signing-private.pem --public-key morp-signing-public.pem
```

Create and sign a release manifest:

```bash
morp-provenance create . --type source_release --signing-key morp-signing-private.pem
```

Verify both the signature and the expected signer identity:

```bash
morp-provenance verify . --trusted-public-key morp-signing-public.pem
```

**Key handling:** never commit a private key. Keep at least one encrypted offline backup. Publish the public-key fingerprint through a separate trusted channel (for example, the repository's verified release page or an institutional profile). A public key embedded in a signature proves that the signature matches that key, but does not independently establish the key owner's identity.

## File attribution

Text-based source and documentation files carry SPDX copyright and license identifiers. `.reuse/dep5` provides fallback coverage for formats that do not support comments, including JSON and the license/notice documents. The coverage check is:

```bash
python scripts/check_provenance_coverage.py
```

## What this does — and does not — guarantee

- Hashes and Merkle roots detect content changes relative to a retained manifest.
- A valid Ed25519 signature proves that the matching private key signed the manifest. Trust in the signer depends on independently authenticating the public key.
- A manifest does not prevent copying, editing or deletion. Keep release manifests and signatures in independent locations such as GitHub Releases, a transparency log, and a DOI archive.
- Visible or embedded watermarks can support attribution, but can be cropped, stripped or altered. They are not a substitute for signed manifests and preserved source records.
- The current release signs only when the maintainer explicitly requests it; experiment manifests are generated locally and are unsigned by default. If an analysis step adds or changes derived files after a manifest has been signed, the manifest is refreshed and the old detached signature no longer matches; sign the refreshed manifest again before distributing it.

For a stronger release chain, the next integration target is GitHub Artifact Attestations/Sigstore and an independently archived release record.
