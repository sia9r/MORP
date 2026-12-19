# MORP 1.6.6 — PySOA validation report (Audit 3)
Date: 2026-12-14

## Executed tests
Command:
`pytest -q tests/test_pysoa_reference.py tests/test_pysoa_reproduction.py tests/test_pysoa_benchmark_suites.py`

Result: **20 passed** in 42.86 seconds.

These tests cover PySOA reference behavior, reproduction integration, CEC protocol metadata, benchmark adapter compatibility and selected experiment behavior. They do not prove parity with MATLAB or correctness of every algorithm in MORP.

## Executed provider audit
Command:
`python -m metaheuristic_lab.benchmarks.pysoa_cec_audit --probes 5 --seed 2026`

Result: `partial`
- Expected instances: 126
- Loaded: 122
- Passed: 122
- Partial: 0
- Failed: 0
- Missing: 4

### CEC 2019
All 10 official functions loaded:
- F01 D=9, [-8192,8192], target 1
- F02 D=16, [-16384,16384], target 5
- F03 D=18, [-4,4], target 13.712062001703194
- F04-F10 D=10, [-100,100], target 1

All 10 passed finite seeded probes, exact repeatability checks, and provider optimum-vector checks. Validation level is provider metadata/reference-vector self-consistency, not independent MATLAB parity.

### CEC 2017
For each of D=10,30,50,100 the provider supplies 28/29 functions. F2 is correctly withdrawn; F30 is expected in the 29-function final suite but absent from bundled `opfunu-core 2026.0`. This is a separate suite-coverage issue and does not invalidate CEC 2019.

## Environment / full-suite status
The complete repository test suite was attempted but did not complete within the execution window. Only the targeted PySOA test group is certified here.

## MATLAB source retrieval
The official CEC2019 repository is public and lists `Matlab version.zip`, `C version.zip`, and the technical definitions PDF. The web session could inspect repository metadata but could not retrieve the binary ZIP into the local execution container. Therefore no claim of MATLAB parity is made.
Official repository: https://github.com/P-N-Suganthan/CEC2019
Official report: https://dfzljdn9uc3pi.cloudfront.net/2025/cs-2671/1/CEC2019.pdf

The PySOA MATLAB File Exchange listing links to the authors' GitHub repository and describes MATLAB implementation v1.1.0, dated 27 Nov 2024:
https://www.mathworks.com/matlabcentral/fileexchange/175654-a-novel-bio-inspired-python-snake-optimization-algorithm

## Release decision
No executable benchmark or algorithm code was modified. Do not label this audit package as a new executable MORP release. It is a verified test/audit addendum to MORP 1.6.6.

## Next implementation gate
1. Retrieve the official CEC MATLAB source ZIP locally.
2. Run reference parity tests for F01-F10 at deterministic points.
3. Inspect the authors' exact PySOA MATLAB code and compare line-by-line to `algorithms/pysoa.py`.
4. Fix any confirmed discrepancies with regression tests.
5. Add an explicit paper-reported vs official CEC protocol selector and provenance.
6. Run UI, planner, runner, storage, and full test suites before issuing MORP 1.6.7.
