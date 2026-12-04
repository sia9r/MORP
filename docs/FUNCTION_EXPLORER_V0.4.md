<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-4A4592DF435044CE
-->

# MORP v0.4.0 — Benchmark & Function Explorer

## Delivered

- Equation and descriptive metadata for Sphere, Rosenbrock, Rastrigin, Ackley and Griewank.
- Search bounds, known global optimum, optimum position, landscape description,
  separability, convexity and smoothness metadata.
- `GET /api/v1/benchmarks?dimension=D` returns the metadata for the executable classical catalog.
- `GET /api/v1/benchmarks/{name}/surface?dimension=D&resolution=31` returns a sampled 2D slice.
- The first two coordinates vary across the visualization window.
- For D > 2, coordinates x3...xD are fixed at the known global-optimum coordinate for that function.
- The web interface renders a 2D heatmap and an isometric 3D surface projection.
- The 3D view includes a rotation slider; plot resolution is configurable.
- Researchers can search the function catalog, select multiple functions for side-by-side
  landscape comparison, and send a selected function to the Experiment Studio.

## Surface endpoint

Example:

```http
GET /api/v1/benchmarks/Rastrigin/surface?dimension=30&resolution=31
```

The response includes:
- `x_axis`, `y_axis`: sampled coordinate values.
- `z_grid`: raw objective values, indexed as `[y_index][x_index]`.
- `plot_bounds`: representative visualization window.
- `minimum`, `maximum`: raw objective range over the sampled slice.
- `fixed_coordinate`, `fixed_coordinates_text`, `slice_definition`: explicit slice semantics.

Resolution is restricted to 11–61 points per axis to keep local response sizes bounded.

## Important scientific interpretation

The 2D and 3D displays visualize a two-coordinate slice of the selected D-dimensional
function. When D > 2, the remaining coordinates are held at the known global-optimum
coordinate. This is not a projection over all dimensions and should not be described as
the full D-dimensional landscape.

The displayed plot window may be narrower than the full benchmark search domain. The UI
shows both the full search bounds and the representative plot window.

CEC 2005, CEC 2017, CEC 2019 and other external suites are not included as executable
choices in this release. They should be added only after the benchmark definitions,
data files, mappings, bias conventions and reference checks have been independently
verified. The current executable catalog remains the five classical functions.
