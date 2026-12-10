<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CEC-ENGINEERING-0130
-->

# MORP v0.13.0 — CEC & Engineering Benchmark Expansion

## 1. CEC provider coverage

MORP keeps CEC source code and data outside its Apache-2.0 source distribution. The optional `cec` extra installs the third-party `opfunu-core` distribution, which exposes the `opfunu` Python import and documents CEC competition function modules for these years:

- CEC 2005
- CEC 2008
- CEC 2010
- CEC 2013
- CEC 2014
- CEC 2015
- CEC 2017
- CEC 2019
- CEC 2020
- CEC 2021
- CEC 2022

Install it in the same Python environment as MORP:

```bash
python -m pip install -e ".[cec]"
```

The `opfunu-core==2026.0` package is GPL-3.0-only and is an optional third-party dependency. It is not vendored, copied into MORP, or required for the built-in classical benchmarks. Review the provider's license and citation request before using or redistributing an environment that combines it with other software.

### Adapter behavior

`benchmarks.opfunu_provider` discovers classes using the provider's `get_functions_based_classname(year)` interface. It maps compatible classes to `ContinuousProblem` instances and records:

- CEC year and function identifier;
- provider distribution, version, class name and license;
- dimension-specific bounds and scalar `f_global`;
- all supplied `x_global` candidates that match the requested dimension;
- the first candidate whose evaluated objective reproduces `f_global` within the declared numerical tolerance;
- per-function skip reasons for missing identifiers, duplicate IDs, unsupported dimensions, invalid bounds or inconsistent provider reference data.

A provider class with no usable optimum vector may still be exposed with an explicit `reference_validation` note; the adapter uses the bounds midpoint only for visualization coordinates and does not label it as a reference optimum. A class whose supplied optimum candidates disagree with `f_global` is skipped.

The API endpoint `/api/v1/benchmarks/suites?dimension=D` reports availability, loaded/discovered/skipped counts, provider version, installation hint and the validation boundary for each of the 11 years.

### Provider integration audit

Run:

```bash
morp-cec-audit --dimension 10 --probes 5 --seed 2026 --output-dir artifacts/cec-audit
```

The command writes `cec_audit.json` and `cec_audit.md`. It checks finite ordered bounds, finite objective values at seeded uniform probes, exact repeatability at a fixed probe, and the provider's `x_global` versus `f_global` agreement when an optimum vector is available.

Use `--allow-partial` when a provider intentionally lacks some vectors or dimension-specific classes and a partial report is acceptable. The report retains the `partial` status. Without this flag, a partial result exits non-zero. A missing provider exits with status 2.

**Scientific boundary:** this audit is not a reproduction of official CEC source code or data files. It does not validate every shift vector, rotation matrix, shuffle/permutation, bias, deleted function ID, supported dimension, competition track or technical-report revision against an authoritative reference implementation. It also does not prove global optimality. Year-level provider support must not be interpreted as coverage of every CEC competition track for that year.

## 2. Built-in engineering catalog

The Engineering Registry now exposes eight built-in executable formulations:

| Problem | Variables | Constraints | Notes |
|---|---:|---:|---|
| Pressure Vessel | 4 | 4 | Stepped shell/head thickness; continuous radius and length |
| Tension / Compression Spring | 3 | 5 | Integer active-coil count |
| Welded Beam | 4 | 5 | Cost objective plus tip-deflection objective for NSGA-II |
| Three-Bar Truss | 2 | 3 | Symmetric structural sizing formulation |
| Cantilever Beam | 5 | 1 | Five segment thicknesses and tip-deflection limit |
| Speed Reducer | 7 | 11 | Integer gear tooth count and continuous dimensions |
| Gear Train Design | 4 | 0 | Four integer gear-tooth counts; exhaustive finite-domain reference |
| Tubular Column Design | 2 | 6 | Yield, buckling and dimensional constraints |

Every model is registered through the same `EngineeringProblem` contract. The registry reports named variables, bounds, variable types, objective labels, raw constraint residuals and normalized feasibility violations.

### Gear Train Design

Decision vector:

\[
 x=[T_d,T_b,T_a,T_f],\qquad T_i\in\{12,13,\ldots,60\}.
\]

Objective:

\[
 \min f(x)=\left(\frac{1}{6.931}-\frac{T_dT_b}{T_aT_f}\right)^2.
\]

MORP's stored discrete reference is:

- design: `(Td, Tb, Ta, Tf) = (16, 19, 43, 49)`;
- objective: `2.7008571488865134e-12`.

The reference value is obtained by exhaustive enumeration of all \(49^4\) integer designs, rather than by treating the continuous target ratio as exactly attainable. Equivalent gear products may yield additional tied designs.

### Tubular Column Design

Decision vector and bounds:

\[
 x=[d,t],\quad 2\le d\le14\;\mathrm{cm},\quad 0.2\le t\le0.8\;\mathrm{cm}.
\]

Objective:

\[
 \min f(d,t)=9.8dt+2d.
\]

Constants used by this implementation:

- axial load \(P=2500\;\mathrm{kgf}\);
- yield stress \(\sigma_y=500\;\mathrm{kgf/cm^2}\);
- elastic modulus \(E=0.85\times10^6\;\mathrm{kgf/cm^2}\);
- column length \(L=250\;\mathrm{cm}\).

Constraints use the convention \(g_i(x)\le0\):

\[
\begin{aligned}
 g_1&=\frac{P}{\pi dt\sigma_y}-1, &
 g_2&=\frac{8PL^2}{\pi^3Edt(d^2+t^2)}-1,\\
 g_3&=\frac{2}{d}-1, &
 g_4&=\frac{d}{14}-1,\\
 g_5&=\frac{0.2}{t}-1, &
 g_6&=\frac{t}{0.8}-1.
\end{aligned}
\]

For these exact constants and equations, the implementation stores the active-constraint candidate:

- design: `d = 5.451156234254511 cm`, `t = 0.29196547714369636 cm`;
- objective: `26.499496891514767`.

The candidate is checked for feasibility and objective reproduction in the test suite. Literature sources sometimes report different numerical values for variants of this model; comparisons must use identical constants, equations and units. The objective is a published benchmark cost proxy, not a currency-denominated manufacturing quote.

## 3. Installation, API and commands

```bash
# Install MORP with the optional CEC provider
python -m pip install -e ".[cec]"

# Inspect the benchmark suite availability for D=10
python -c "from metaheuristic_lab.benchmarks.registry import get_benchmark_suite_status; print(get_benchmark_suite_status(10))"

# Audit the optional CEC provider
morp-cec-audit --dimension 10 --probes 5 --seed 2026 --output-dir artifacts/cec-audit

# List executable engineering problems through the local API
curl http://127.0.0.1:8000/api/v1/engineering/problems
```

## 4. Explicit non-goals and remaining work

v0.13.0 does **not** claim that MORP contains every CEC function or every engineering optimization problem. In particular:

- CEC provider coverage remains conditional on third-party class availability and supported dimensions.
- Full technical-report conformance and independent CEC reference-output verification remain open.
- No official CEC data files are bundled by MORP.
- The engineering catalog does not yet include broad electrical power-system, energy dispatch, chemical-process, heat-exchanger, finite-element or multiphysics suites.
- The built-in formulations need further independent cross-checking against authoritative reference implementations and consistent literature variants.
- A successful optimization run is not proof of a globally optimal engineering design.

## References

- OPFUNU-core documentation and supported CEC year list: <https://ltsim.github.io/opfunu-core/>.
- OPFUNU-core package metadata, GPL-3.0-only license and installation interface: <https://pypi.org/project/opfunu-core/>.
- Nguyen Van Thieu (2024), “Opfunu: An Open-source Python Library for Optimization Benchmark Functions,” *Journal of Open Research Software*, 12(1), 8. DOI: <https://doi.org/10.5334/jors.508>.
- Sandgren (1990), “Nonlinear integer and discrete programming in mechanical design optimization,” *Journal of Mechanical Design*, 112(2), 223–229.
- “A Comparative Study of Metaheuristic Algorithms for Solving Real-World Engineering Design Problems,” *Computer Modeling in Engineering & Sciences*, 139(1), 2023, tubular-column formulation: <https://www.techscience.com/CMES/v139n1/55100/html>.
