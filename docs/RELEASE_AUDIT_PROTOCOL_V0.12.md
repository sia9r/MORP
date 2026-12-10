<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-RELEASE-AUDIT-PROTOCOL-0120
-->

# MORP v0.12.0 — Release Audit Protocol

## Purpose

The release audit is a repeatable, machine-readable implementation-contract check for the built-in optimizer and classical benchmark catalogs. It is intended to catch broken declared optima, objective-budget drift, bounds violations, invalid result metadata, inconsistent convergence traces and same-seed nondeterminism before a release is packaged.

It is not a benchmark leaderboard, performance certification, proof of global convergence or substitute for peer-reviewed independent validation.

## Run the audit

After installing the project:

```bash
python -m pip install -e ".[dev]"
morp-audit --dimension 5 --max-evals 64 --seed 2026 --population-size 6 \
  --output-dir artifacts/release-audit
```

Equivalent module invocation:

```bash
python -m metaheuristic_lab.validation.release_audit \
  --dimension 5 --max-evals 64 --seed 2026 --population-size 6 \
  --output-dir artifacts/release-audit
```

The command exits with status `0` only when every audit row passes. Invalid protocol arguments fail before execution.

## Audit stages

### 1. Declared benchmark optimum checks

For each built-in classical benchmark, the audit:

- reads the declared `optimum_vector`;
- checks the vector shape and finite coordinates;
- verifies the vector lies inside the benchmark bounds;
- evaluates the objective at that vector;
- compares the evaluated value with `ContinuousProblem.optimum` using the declared numerical tolerance.

This verifies internal agreement between the formula, reference vector and metadata. It does not independently establish that a claimed reference optimum is globally correct; that requires an authoritative external source or independent mathematical proof.

### 2. Optimizer × benchmark contract matrix

Every built-in optimizer is executed against every built-in classical benchmark using the same fixed seed and evaluation budget. The audit checks:

- exact NFE accounting;
- algorithm, benchmark and seed identity;
- best-position dimension and bound feasibility;
- finite best fitness that is not numerically below the declared global optimum;
- finite, non-negative runtime metadata;
- equality between reported and independently re-evaluated best fitness;
- non-empty, in-budget and monotonic convergence NFE that reaches the full requested budget;
- finite, non-increasing best-so-far values;
- agreement between the final trace value and the returned best fitness.

Population size is passed only to constructors that declare that parameter. Plugins and optional CEC providers are intentionally excluded so that the built-in release gate is stable and does not imply third-party certification.

### 3. Fixed-seed repeatability

Each built-in optimizer is run twice with the same seed on Sphere, Rastrigin and Rosenbrock. The audit compares best positions, best fitness and the full best-so-far convergence trace. Runtime is deliberately not compared because wall-clock timing is environment-dependent.

## Output artifacts

The output directory contains:

- `release_audit.json` — complete protocol, environment, summary and per-case results;
- `release_audit.md` — human-readable summary and result matrices;
- `provenance.json` — SHA-256 file manifest and Merkle root for the two reports.

The timestamp and environment metadata are recorded for traceability. Therefore the report files are not byte-for-byte reproducible across runs, even when the algorithm results are identical.

## Release packaging

Build a version-consistent ZIP and SHA-256 sidecar:

```bash
python scripts/package_release.py \
  --project-root . \
  --output artifacts/MORP_v0.12.0_Release.zip
```

The packager verifies:

- matching package, API, web, project and citation versions;
- required release documentation and legal files;
- absence of symlinks, credential-like filenames and private-key PEM markers;
- exclusion of caches, build outputs, virtual environments and runtime result folders;
- unique, safe ZIP member paths with no traversal components;
- successful ZIP CRC verification and expected project version.

The archive uses sorted paths and a fixed ZIP timestamp by default. Given identical source bytes and the same packager version, it produces a deterministic archive. The `.sha256` sidecar is generated next to the ZIP.

A clean archive is not a cryptographic signature. Publish the checksum over a trusted channel, and use the existing optional Ed25519 provenance-signing workflow when authenticated publisher identity is required.

## Interpretation and limitations

- A passing smoke matrix establishes contract compliance only at the tested dimension, seed and NFE budget.
- It does not establish that an optimizer reaches the global optimum or outperforms another optimizer.
- Fixed-seed repeatability is not evidence of robustness across seeds.
- Built-in analytic optimum metadata is checked for internal consistency, not externally certified.
- The optional CEC adapter and third-party plugins are excluded from this built-in audit.
- Cross-platform and supported-Python claims require successful GitHub Actions matrix runs; a local run on one environment cannot establish them.
- The web production build requires the actual dependency-backed Vite build; syntax checks alone are insufficient.
- Dependency vulnerability status changes over time and must be checked by the release pipeline at publication time.
