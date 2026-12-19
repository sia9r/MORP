# MORP / PySOA — CEC 2019 Source Reconciliation (Audit 2)
Date: 2026-12-14
Base: MORP 1.6.6; PySOA paper DOI 10.1007/s10586-026-05958-5

## Executive finding
The PySOA paper's Table 3 reports D=10 and [-100,100] for all CEC 2019 functions. This conflicts with the official CEC 2019 100-Digit Challenge technical report and with the mathematical structure of F01-F03. Do not force D=10 for F01-F03 by changing only UI or metadata.

## Primary sources inspected
1. Price, Awad, Ali & Suganthan, *The 100-Digit Challenge: Problem Definitions and Evaluation Criteria...*, NTU technical report, Nov 2018. Official report states:
   - F01: D=9, [-8192,8192]
   - F02: D=16, [-16384,16384]
   - F03: D=18, [-4,4]
   - F04-F10: D=10, [-100,100]
   - All ten functions' target optimum is 1.0.
   It also explains F01-F03 have special dimension structures and are not rotated; F04-F10 are shifted and rotated.
2. Diab et al., *PySOA: a novel bio-inspired python snake optimization algorithm*, Cluster Computing 29:274 (2026), DOI 10.1007/s10586-026-05958-5. Its Table 3 reports D=10 and [-100,100] for all ten CEC 2019 functions, 30 runs, 500 iterations, population 30, NFE 15,000.
3. Official CEC2019 repository by P-N. Suganthan includes a `Matlab version.zip`, `C version.zip`, and the benchmark definitions report.
4. OPFUNU's CEC 2019 provider documentation and vendored MORP source were inspected. MORP's current adapter explicitly instantiates F01-F03 at 9,16,18 and F04-F10 at 10.

## Why D=10 is not a safe override
- F01's official specification fixes D=9 and uses a D-specific Chebyshev constant (the report gives d=72.661 for D=9).
- F02's inverse-Hilbert construction uses n=sqrt(D), so the documented matrix construction requires a square dimension; D=10 is not valid for that construction.
- F03 uses n=D/3 in the Lennard-Jones cluster definition, so D must be divisible by 3; D=10 does not satisfy it.
Therefore Table 3's uniform D=10 cannot be assumed to describe the official CEC2019 F01-F03 definitions. This is a source discrepancy that must be recorded, not silently "fixed".

## Protocol decision
### Valid next baseline
Use official CEC 2019 function definitions/dimensions/bounds, while matching the paper's computational budget:
- 10 functions
- 30 independent runs
- population 30
- 500 full-population updates / nominal 15,000 NFE
- deterministic seed policy, record base seed and per-run seeds
- PySOA + six chosen comparators
Label this clearly as: "Official CEC 2019 functions with PySOA-paper evaluation budget; not an exact reproduction of PySOA Table 3."

### Exact paper-table replication
Do not claim this is possible for F01-F03 unless the authors' exact benchmark source demonstrates a valid alternative definition. The article's MATLAB source is at MathWorks File Exchange 175654 (PySOA source); the article separately links to the CEC2019 NTU source repository. The NTU repository's official Matlab archive is available, but binary extraction/parity against MATLAB is still pending in this audit.

## Critical validation still required before launch
1. Extract the official NTU `Matlab version.zip` and inspect F01-F10 source and data.
2. Compare MORP's OPFUNU vendored functions with MATLAB outputs on fixed deterministic input vectors, including documented optimum vectors.
3. Verify reported optimum values in MORP against official report. Do not assume OPFUNU metadata is correct merely because the provider loads.
4. Verify objective wrapper subtracts/adds bias consistently and Success Tolerance is computed against the validated target optimum (official report target is 1.0 for all functions).
5. Verify per-function D, bounds, shift/matrix files and finite/repeatable evaluations.
6. Only after parity passes, run the 2,100-run baseline.

## Current user-facing decision
The user's UI shows global Dimension=10, but the fixed CEC adapter overrides it for official F01-F03. That is expected under the official protocol. The first 12/70 preview rows are only a display truncation; the server plan says the full 70-cell matrix exists. Do not force the preview to show all 70 just to proceed.

## Scope
No algorithm or benchmark formula was changed in this audit. No successful full MATLAB parity test is claimed. No new executable release is claimed. The next coding change should add an explicit protocol selector and provenance labels only after reference behavior is established.
