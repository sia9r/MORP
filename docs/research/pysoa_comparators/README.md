# PySOA Comparator Baseline Set in MORP

MORP is the general-purpose research platform; PySOA is one optimizer under evaluation. This directory documents the comparators used by the PySOA paper and their status in MORP.

- [Batch 01 — HSO, BPBO, DMOA, SO](batch_01/README.fa.md)
- [Batch 02 — HO, MSA, POA, GFA, KLA](batch_02/README.fa.md)

The remaining paper comparators are GWO and WOA (already present in MORP), TS, COVIDOA and the CMA-ES-labelled entry. The latter requires resolving the paper's inconsistent CMA-SE/CMA-ES/CMS-ES label against cited reference [9] (xSCMA-ES).

No implementation is considered MATLAB-parity-certified until the source revision, license, initialization, boundary handling, random stream, NFE sequence, and intermediate population/fitness traces have been compared.
