<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-ENGINEERING-INDEX-0140
-->

# Engineering Optimization

The built-in registry contains **13 executable engineering formulations** across mechanical, structural and power-system generation scheduling:

- Pressure Vessel, Tension/Compression Spring, Welded Beam, Three-Bar Truss, Cantilever Beam and Speed Reducer.
- Gear Train Design and Tubular Column Design.
- I-Beam Design, Multi-Disc Clutch Brake and Piston Lever Design.
- Smooth three-unit Economic Load Dispatch and its non-convex valve-point variant.

Use `morp-engineering-audit` to run the built-in evaluation and reference-design checks. The Engineering API exposes the registry to the existing GUI and supports single-objective search; I-Beam and Multi-Disc Clutch Brake also expose multiobjective views through NSGA-II.

The exact equations, bounds, units, references, reference designs and scientific limitations for the v0.14 additions are documented in [`ENGINEERING_EXPANSION_V0.14.md`](ENGINEERING_EXPANSION_V0.14.md). The historical six-problem implementation is documented in [`ENGINEERING_OPTIMIZATION_LAB_V0.10.md`](ENGINEERING_OPTIMIZATION_LAB_V0.10.md).

This is a representative benchmark catalog, not an exhaustive engineering suite. Full AC/DC OPF, complete TEMA heat-exchanger rating, chemical process synthesis and finite-element structural optimization are not included in v0.14. A passing catalog audit is not proof of global optimality, code compliance or equipment safety.
