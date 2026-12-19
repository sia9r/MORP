# MORP 1.4.0 — Algorithm Catalog

MORP 1.4.0 contains 29 built-in algorithms.

## PySOA paper focal method
- PySOA — published algorithm; MORP port follows the public MATLAB reference operation order. NumPy RNG differs from MATLAB.

## Fourteen PySOA comparator names
- Already present before research batches: GWO, WOA.
- Batch 01: HSO, BPBO, DMOA, SO.
- Batch 02: HO, MSA, POA, GFA, KLA.
- Batch 03: TS, COVIDOA, xSCMA-ES.

## Validation status
- HSO: author source port, MATLAB parity pending.
- BPBO, DMOA, SO: paper-derived, author source parity pending.
- HO: author MATLAB source reviewed/translated, stochastic parity pending.
- MSA, POA, GFA, KLA: paper-derived; source/parity caveats in batch dossiers.
- TS, COVIDOA: paper-derived; author MATLAB parity pending.
- xSCMA-ES: provisional reconstruction; not a certified implementation.
- PySOA: source-faithful algorithmic port; NumPy RNG not bitwise MATLAB-compatible.

Passing runtime/NFE tests does not establish mathematical equivalence or reproduce the published result tables.
