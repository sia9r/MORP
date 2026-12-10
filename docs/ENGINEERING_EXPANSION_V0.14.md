<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-ENGINEERING-EXPANSION-0140
-->

# MORP v0.14.0 — Advanced Engineering & Power-System Benchmarks

## Scope

v0.14.0 expands the built-in engineering registry from eight to thirteen executable models. Five formulations are added:

1. I-Beam Design
2. Multi-Disc Clutch Brake
3. Piston Lever Design
4. Three-Unit Economic Load Dispatch (smooth quadratic costs)
5. Three-Unit Economic Load Dispatch (valve-point costs)

The existing Engineering API and GUI discover these models through the registry-backed `/api/v1/engineering/problems` endpoint. I-Beam and Multi-Disc Clutch Brake expose two objectives and can be sent to the existing NSGA-II Pareto runner.

This is a representative expansion, not a claim that every engineering discipline or literature benchmark has been implemented.

## I-Beam Design

### Variables

\[
x=(b,h,t_w,t_f)
\]

| Variable | Bounds | Unit | Meaning |
|---|---:|---|---|
| \(b\) | [10, 50] | cm | Flange width |
| \(h\) | [10, 80] | cm | Overall section height |
| \(t_w\) | [0.9, 5] | cm | Web thickness |
| \(t_f\) | [0.9, 5] | cm | Flange thickness |

### Objectives

The primary objective is the published vertical-deflection surrogate:

\[
\min f_1(x)=\frac{5000}{I}
\]

\[
I=\frac{t_w(h-2t_f)^3}{12}
+\frac{bt_f^3}{6}
+2bt_f\left(\frac{h-t_f}{2}\right)^2
\]

MORP also exposes cross-sectional area as a second Pareto objective:

\[
\min f_2(x)=A=2bt_f+t_w(h-2t_f)
\]

This second objective is an explicit MORP multiobjective extension; it is not represented as a separate objective in every source variant.

### Constraints

\[
g_1(x)=A-300\leq0
\]

\[
g_2(x)=
\frac{180000h}
{t_w(h-2t_f)^3+2bt_w[4t_f^2+3h(h-2t_f)]}
+
\frac{15000b}
{(h-2t_f)t_w^3+2t_wb^3}
-56\leq0
\]

The catalog contains a published feasible regression point \((b,h,t_w,t_f)=(50,80,0.9,2.321675)\). It is not labelled as a global optimum because the literature contains formulation and constraint variants with different reported candidates.

Reference formulations:
- [Novel Hybrid Crayfish Optimization Algorithm and Self-Adaptive Differential Evolution for Solving Complex Optimization Problems, Symmetry (2024), 16(7), 927](https://www.mdpi.com/2073-8994/16/7/927)
- [I-Beam formulation and constraints in an engineering benchmark survey](https://riunet.upv.es/server/api/core/bitstreams/71759cf6-fcc2-482f-834d-7ba54326135b/content)

## Multi-Disc Clutch Brake

### Variables

\[
x=(r_i,r_o,t,F,Z)
\]

| Variable | Bounds | Unit | Meaning |
|---|---:|---|---|
| \(r_i\) | [60, 80] | mm | Inner friction radius |
| \(r_o\) | [90, 110] | mm | Outer friction radius |
| \(t\) | [1, 3] | mm | Disc thickness |
| \(F\) | [600, 1000] | N | Actuator force |
| \(Z\) | [2, 9], integer | count | Friction interfaces |

### Primary objective

\[
\min m=\pi(r_o^2-r_i^2)t(Z+1)\rho,\quad
\rho=7.8\times10^{-6}\;\mathrm{kg/mm^3}
\]

### Derived quantities

\[
A=\pi(r_o^2-r_i^2)
\]

\[
R_{sr}=\frac{2}{3}\frac{r_o^3-r_i^3}{r_o^2-r_i^2}
\]

\[
P_{rz}=\frac{F}{A},\qquad
V_{sr}=\frac{\pi R_{sr}n}{30},\quad n=250\;\mathrm{rpm}
\]

\[
M_h=\frac{2}{3}\mu FZ\frac{r_o^3-r_i^3}{r_o^2-r_i^2},
\quad \mu=0.6
\]

The published torque expression returns N·mm. It is converted to N·m before calculating stopping time:

\[
T=\frac{I_z(\pi n/30)}{M_h/1000+M_f},
\quad I_z=55\;\mathrm{kg\,m^2},\quad M_f=3\;\mathrm{N\,m}
\]

### Constraints

\[
20+r_i-r_o\leq0
\]

\[
(Z+1)(t+0.5)-30\leq0
\]

\[
P_{rz}-1\leq0
\]

\[
P_{rz}V_{sr}-1(10000)\leq0
\]

\[
V_{sr}-10000\leq0
\]

\[
T-15\leq0,\quad 60000-M_h\leq0,\quad -T\leq0
\]

Here \(10\;\mathrm{m/s}\) is converted to \(10000\;\mathrm{mm/s}\), and \(40\;\mathrm{N\,m}\) is converted to \(40000\;\mathrm{N\,mm}\) in the torque-capacity residual. MORP records all raw residuals and declared scales.

MORP's second objective is stopping time \(T\), enabling a mass-versus-stopping-time Pareto view. The canonical literature formulation is mass minimization with stopping time as a constraint; the two-objective view is an explicit MORP extension.

The reference point \((70,90,1,1000,2)\) reproduces the published best-known feasible mass \(2.3524245790\times10^{-1}\) for the stated constants. This is a regression target, not a proof of global optimality.

References:
- [Improved Coati Optimization Algorithm for Solving Constrained Engineering Optimization Problems, Journal of Computational Design and Engineering (2023), 10(6), 2223–2250](https://doi.org/10.1093/jcde/qwad095)
- [Multiple-Disc Clutch Brake Design Problem, Mathematics (2025), 13(9), 1500](https://www.mdpi.com/2227-7390/13/9/1500)

## Piston Lever Design

### Variables

\[
x=(H,B,D,X)
\]

| Variable | Bounds | Unit | Meaning |
|---|---:|---|---|
| \(H\) | [0.05, 500] | in | Installation height |
| \(B\) | [0.05, 500] | in | Cylinder hinge offset |
| \(D\) | [0.05, 120] | in | Piston diameter |
| \(X\) | [0.05, 500] | in | Horizontal lever position |

The model represents the piston lever moving from \(0^\circ\) to \(45^\circ\).

### Objective

\[
\min f(x)=\frac{\pi D^2}{4}(L_2-L_1)
\]

### Derived geometry and constants

\[
L_1=\sqrt{(X-B)^2+H^2}
\]

\[
L_2=\sqrt{(X\sin\theta+H)^2+(B-X\cos\theta)^2}
\]

\[
R=
\frac{|-X(X\sin\theta+H)+H(B-X\cos\theta)|}{L_1}
\]

\[
F=\frac{\pi PD^2}{4}
\]

\[
\theta=45^\circ,\quad Q=10000\;\mathrm{lbf},\quad
L=240\;\mathrm{in},\quad
M_{\max}=1.8\times10^6\;\mathrm{lbf\,in},\quad
P=1500\;\mathrm{psi}
\]

### Constraints

\[
QL\cos\theta-RF\leq0
\]

\[
Q(L-X)-M_{\max}\leq0
\]

\[
1.2(L_2-L_1)-L_1\leq0
\]

\[
D/2-B\leq0
\]

The stored reference point is \((H,B,D,X)=(0.05,2.041513592,4.083027184,120)\). The last digits are rounded to satisfy the active geometric constraint in the implementation. The reported objective is approximately 8.41269835.

References:
- [A Comparative Study of Metaheuristic Optimization Algorithms for Solving Real-World Engineering Design Problems, Computer Modeling in Engineering & Sciences (2023)](https://www.sciencedirect.com/org/science/article/pii/S1526149223001194)
- [Piston Lever Design, IOP Conference Series / Engineering Optimization (2026)](https://iopscience.iop.org/article/10.1088/2631-8695/ae4b85)

## Economic Load Dispatch — Three Units

### Variables and bounds

\[
x=(P_1,P_2,P_3)\quad\mathrm{MW}
\]

\[
100\leq P_1\leq600,\quad
100\leq P_2\leq400,\quad
50\leq P_3\leq200
\]

Demand is \(P_D=850\;\mathrm{MW}\). The smooth no-loss model is:

\[
\min C(P)=\sum_{i=1}^{3}(a_i+b_iP_i+c_iP_i^2)
\]

| Unit | \(a_i\) | \(b_i\) | \(c_i\) |
|---|---:|---:|---:|
| 1 | 561 | 7.92 | 0.001562 |
| 2 | 310 | 7.85 | 0.001940 |
| 3 | 78 | 7.97 | 0.004820 |

\[
P_1+P_2+P_3\geq850
\]

Because every unit has positive marginal cost over its range, minimizing cost drives the balance constraint to equality. The stored reference is the KKT equal-incremental-cost solution of this stated convex model:

- \(P_1\approx393.16983695\;\mathrm{MW}\)
- \(P_2\approx334.60375531\;\mathrm{MW}\)
- \(P_3\approx122.22640774\;\mathrm{MW}\)
- Fuel cost \(\approx8194.35612127\) cost units per hour.

This is the smooth no-loss variant. It does not include transmission losses, ramp limits, prohibited operating zones, reserve constraints or unit commitment.

Reference:
- Wood & Wollenberg, *Power Generation, Operation, and Control*, 2nd ed., Wiley, 1996. A reproduced three-unit 850 MW test case is also available in [this university research source](https://researchonline.ljmu.ac.uk/id/eprint/5567/1/361511.pdf).

## Economic Load Dispatch — Valve-Point Variant

The second ELD model adds the valve-point ripple term:

\[
C_i(P_i)=a_i+b_iP_i+c_iP_i^2+
|e_i\sin(f_i(P_i^{min}-P_i))|
\]

with:

| Unit | \(e_i\) | \(f_i\) | \(P_i^{min}\) |
|---|---:|---:|---:|
| 1 | 300 | 0.0315 | 100 |
| 2 | 200 | 0.042 | 100 |
| 3 | 150 | 0.042 | 50 |

This makes the objective non-convex and is suitable for comparative metaheuristic experiments. MORP deliberately declares no global optimum for this variant. The smooth-model KKT dispatch is stored only as a feasible regression point.

Reference:
- Wood & Wollenberg, *Power Generation, Operation, and Control*, 2nd ed., Wiley, 1996; valve-point coefficients reproduced in [this ELD benchmark source](https://researchonline.ljmu.ac.uk/id/eprint/5567/1/361511.pdf).

## Audit and use

Run the catalog audit:

```bash
morp-engineering-audit --output-dir artifacts/engineering-audit
```

The audit checks:
- finite objective and constraint evaluation at each repaired variable-box midpoint;
- deterministic repeated evaluation;
- feasibility of every declared reference design;
- objective agreement for every declared best-known reference design.

The JSON and Markdown reports are accompanied by a SHA-256/Merkle provenance manifest.

The Engineering API lists all built-in models automatically. Single-objective models use `/api/v1/engineering/solve`; multiobjective models use `/api/v1/engineering/multiobjective/run`. The I-Beam and Multi-Disc Clutch Brake models expose their additional objective to NSGA-II.

## Explicitly not included in v0.14.0

- **AC/DC Optimal Power Flow:** no MATPOWER/IEEE bus, generator, transformer or branch case is embedded, and no AC power-flow solver is claimed.
- **Heat exchanger design:** no complete TEMA rating model, heat-transfer correlation set, pressure-drop model or plant-specific cost model is embedded.
- **Chemical process synthesis and reactor-network models:** deferred until complete equation sets, bounds, units, and independent reference cases can be included.
- **Finite-element structural optimization:** not implemented by these algebraic benchmark surrogates.

The next power-system increment should add a documented IEEE/MATPOWER test-case importer and a separately validated DC/AC OPF workflow. The next thermal/process increment should start from a complete open formulation with traceable thermophysical properties and rating constraints rather than a partial objective-only surrogate.
