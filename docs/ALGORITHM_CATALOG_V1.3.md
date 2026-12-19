# Built-in Algorithm Catalog — MORP 1.3.0

MORP 1.3.0 registers 25 built-in continuous, bounded, single-objective minimizers. The original 16 methods remain, batch 01 adds HSO/BPBO/DMOA/SO, and batch 02 adds HO/MSA/POA/GFA/KLA.

## Batch 02 additions

| ID | Name | Core mechanism | Source/validation status |
|---|---|---|---|
| HO | Hippopotamus Optimization | Three phases: herd exploration, predator defense, local escape | Author MATLAB update sequence reviewed; parity pending; Table 4 decay schedule differs from source. |
| MSA | Mantis Search Algorithm | Pursuer/ambush search, attack and sexual cannibalism | Independent paper-derived Python; author MATLAB archive not ported; notation/schedule caveats documented. |
| POA | Pelican Optimization Algorithm | Prey approach and water-surface exploitation | Paper equations; PySOA exploitation schedule differs from original POA constant R. |
| GFA | Gyro Fireworks Algorithm | Expanding/shrinking spiral and collision strategies | Paper-derived 2024 GFA; PySOA Table 4 parameter row is inconsistent with cited GFA paper. |
| KLA | Kirchhoff's Law Algorithm | Objective-dependent resistance and KCL-inspired current flow | Paper-derived interpretation; OCR equation ambiguity and author MATLAB parity pending. |

## Validation policy

All five additions enforce MORP's exact NFE budget, maintain candidate positions inside the declared bounds, and return finite best results in the tested smoke scenarios. The full suite passes 459 tests. Release audit: 25 algorithms × 17 benchmarks, 425 optimizer-matrix checks plus 75 determinism checks and 17 optimum checks; 517/517 passed.

These results validate MORP integration and runtime contracts, not MATLAB equivalence or reproduction of published performance rankings.

See `docs/research/pysoa_comparators/batch_02/README.fa.md` for source details, parameter discrepancies and remaining parity work.
