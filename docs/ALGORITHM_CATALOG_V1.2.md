# Built-in Algorithm Catalog — MORP 1.2.0

MORP 1.2.0 registers 20 continuous, bounded, single-objective minimizers. The original 16 built-in methods remain unchanged. Four research-comparison candidates were added in batch 01:

| ID | Algorithm | Provenance / validation |
|---|---|---|
| HSO | Holistic Swarm Optimization | Port from author MATLAB HSO.m; source-reviewed, MATLAB parity pending |
| BPBO | Birds of Prey-Based Optimization | Independent implementation from published equations; author MATLAB parity pending |
| DMOA | Dwarf Mongoose Optimization Algorithm | Paper-derived candidate; ambiguous movement-vector equation; MATLAB parity unresolved |
| SO | Original Snake Optimizer | Independent implementation from published equations; author MATLAB parity pending |

The 4 methods above are registered and tested against MORP's runtime contract, bounds and exact NFE accounting. They are **not** parity-certified reproductions. Do not describe them as exact MATLAB translations or as fully reproduced Table 4 baselines until the remaining parity checks have been completed.

See `docs/research/pysoa_comparators/batch_01/README.fa.md` and `source_manifest.json` for detailed source references, parameter values, license status and caveats.
