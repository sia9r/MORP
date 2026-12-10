<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-ENGINEERING-DOC-0100
-->

# MORP v0.10.0 — Engineering Optimization Lab

## Scope

The Engineering Optimization Lab adds bounded constrained design models to the existing MORP optimizer contract. It does not replace the classical benchmark registry or the experiment runner. The engineering models use their own named design variables and constraints, then adapt to the existing continuous optimizer interface for single-objective search.

Six built-in formulations are executable:

| ID | Model | Variables | Constraints | Objectives |
|---|---|---:|---:|---:|
| `pressure_vessel` | Pressure vessel design | 4 | 4 | 1 |
| `tension_compression_spring` | Tension/compression spring | 3 | 5 | 1 |
| `welded_beam` | Welded beam design | 4 | 5 | 2 |
| `three_bar_truss` | Three-bar truss | 2 | 3 | 1 |
| `cantilever_beam` | Five-segment cantilever beam | 5 | 1 | 1 |
| `speed_reducer` | Speed reducer | 7 | 11 | 1 |

The formulations are exposed through `GET /api/v1/engineering/problems` and `GET /api/v1/engineering/problems/{problem_id}`. `src/metaheuristic_lab/engineering/catalog.json` is the release-time metadata snapshot; the Python problem classes are the executable source of truth.

## Variable and constraint semantics

A `DesignVariable` declares a name, lower and upper bounds, kind, optional discrete step and unit. Supported kinds:

- `real`: continuous value clipped to bounds.
- `integer`: rounded to the nearest integer and clipped to bounds.
- `binary`: repaired to 0 or 1.
- `discrete`: snapped to a grid anchored at the lower bound using the declared step.

Every `ConstraintSpec` declares a sense and positive scale:

- `le`: feasible when `g(x) <= tolerance`.
- `ge`: feasible when `g(x) >= -tolerance`.
- `eq`: feasible when `abs(h(x)) <= tolerance`.

The raw constraint function values are returned unchanged in `constraint_values`. Each violation is calculated after applying the declared sense and tolerance, then divided by the constraint scale. `total_violation` is the sum of normalized violations. This provides a dimensionless aggregate for comparing residual magnitudes; it does not change the original physical constraint equations.

## Built-in formulation notes

### Pressure vessel

Decision variables are shell thickness `Ts`, head thickness `Th`, radius `R` and cylindrical length `L`. The thickness variables are snapped to 0.0625-inch increments. The objective is the standard fabrication-cost expression:

`0.6224 Ts R L + 1.7781 Th R² + 3.1661 Ts² L + 19.84 Ts² R`.

The four inequalities represent shell thickness, head thickness, required internal volume and maximum cylindrical length. The implementation reproduces the commonly reported reference design cost of approximately 6059.714 at the included regression point.

### Tension/compression spring

The variables are wire diameter `d`, mean coil diameter `D` and integer active-coil count `N`. The objective is `(N + 2) D d²`. The model evaluates the standard shear-stress, deflection, surge-frequency and outside-diameter constraints. An additional `d - D <= 0` geometry constraint prevents nonphysical `D <= d` points from exploiting the denominator in the standard deflection expression.

### Welded beam

The variables are weld thickness `h`, weld length `l`, beam thickness `t` and beam width `b`. The primary objective is the common fabrication-cost expression. Constraints cover shear stress, normal stress, weld geometry, tip deflection and critical buckling load.

The model also exposes a second objective, tip deflection, to support a cost-versus-deflection design trade-off. This is the built-in multiobjective example. The regression point reproduces the familiar fabrication-cost scale near 1.72485. The objective pair is a design trade-off view; users should state this modelling choice in publications.

### Three-bar truss

The two variables are cross-sectional areas `A1` and `A2`. The implementation uses the classical symmetric three-bar stress relations and a normalized benchmark load/stress convention. The objective is proportional to truss volume/weight. The returned units follow the normalized benchmark convention rather than a project-specific physical unit system.

### Cantilever beam

Five segment thicknesses `x1` through `x5` are optimized to minimize the conventional linear weight proxy `0.0624 * sum(xi)`, subject to the five-segment tip-deflection inequality. This is a compact constrained benchmark, not a complete finite-element beam model.

### Speed reducer

Seven variables describe face width, module, tooth count, two shaft lengths and two shaft diameters. The objective and eleven inequalities implement the widely reproduced speed-reducer design benchmark, covering gear geometry/strength, shaft bending/stress, shaft spacing and geometric ratios. Tooth count is integer-repaired.

## Single-objective constrained solver

`POST /api/v1/engineering/solve` accepts:

```json
{
  "problem_id": "pressure_vessel",
  "algorithm": "PSO",
  "seed": 2026,
  "max_evals": 10000,
  "population_size": 40,
  "penalty_method": "adaptive",
  "penalty_factor": 1000
}
```

The available penalty methods are:

- `static`: normalized objective plus a fixed penalty coefficient times total normalized violation.
- `adaptive`: the penalty coefficient increases during the evaluation budget.
- `death`: infeasible candidates receive a large fixed penalty plus their violation.

The objective is scaled by the absolute midpoint objective (with a lower floor of 1) before adding the penalty. The final candidate is repaired and re-evaluated against the original engineering model. MORP reports original objective, raw constraints, normalized violations and feasibility separately from the optimizer's penalized fitness.

Penalty methods can be sensitive to scaling and coefficients. A heuristic result may be infeasible, and a feasible result is not proof of global optimality. For serious studies, repeat across seeds, inspect constraint residuals and compare with a trusted reference solver or published design.

## Multiobjective search

`POST /api/v1/engineering/multiobjective/run` runs NSGA-II. The implementation includes:

- fast non-dominated sorting;
- crowding-distance assignment;
- simulated binary crossover;
- polynomial mutation;
- feasibility-first constraint domination.

A feasible solution dominates an infeasible one. Between infeasible solutions, lower normalized total violation is preferred. Between feasible solutions, ordinary Pareto dominance is used. If no feasible point exists, the final non-dominated set is selected using the constraint-domination relation and is explicitly labelled as having no feasible front.

The returned set is the non-dominated set of the final population. It is not a certificate of the global Pareto front. Population size, seed and NFE budget are recorded.

## User-defined problems

`POST /api/v1/engineering/custom-problems` accepts a JSON problem definition wrapped in a `problem` property. A minimal example:

```json
{
  "problem": {
    "name": "My Beam",
    "variables": [
      {"name": "width", "lower": 1, "upper": 10, "unit": "mm"},
      {"name": "height", "lower": 1, "upper": 20, "unit": "mm"}
    ],
    "objective": "width * height",
    "constraints": [
      {"name": "minimum_area", "expression": "25 - width * height", "sense": "le", "scale": 25}
    ]
  }
}
```

Custom definitions are persisted in `configs/custom_engineering_problems.json`. Expressions are parsed through an allowlisted Python AST. Supported operations are arithmetic, unary signs, powers and approved mathematical functions (`abs`, `min`, `max`, `sqrt`, `exp`, `log`, `log10`, `sin`, `cos`, `tan`, plus `pi` and `e`). Imports, attribute access, indexing, comprehensions, statements and arbitrary function calls are rejected. This is a restricted mathematical expression language, not an unrestricted Python editor.

One to five objectives and up to fifty constraints are accepted. Custom formulas remain the user's responsibility: validate units, domains, constraint direction, scaling and known solutions before using them in research.

## API

- `GET /api/v1/engineering/problems`
- `GET /api/v1/engineering/problems/{problem_id}`
- `GET /api/v1/engineering/plugins`
- `POST /api/v1/engineering/solve`
- `POST /api/v1/engineering/multiobjective/run`
- `GET /api/v1/engineering/custom-problems`
- `POST /api/v1/engineering/custom-problems`

Every completed design search writes `engineering_result.json` and a provenance manifest beneath `results/engineering/`. The manifest detects changes relative to the retained manifest; it is not a publisher signature.

## References and further validation

The pressure-vessel formulation follows the well-known mixed discrete/continuous mechanical design problem discussed by Kannan and Kramer (1994). The welded-beam formulation is a standard constrained design benchmark discussed in the constraint-handling literature, including Deb (2000). The spring, truss, cantilever and speed-reducer equations are widely reproduced engineering design formulations; consult the original formulation/reference used in a study and verify units and constants before publication.

- Kannan, B. K., & Kramer, S. N. (1994). An augmented Lagrange multiplier based method for mixed integer discrete continuous optimization and its applications to mechanical design. *Journal of Mechanical Design*, 116(2), 405–411.
- Deb, K. (2000). An efficient constraint handling method for genetic algorithms. *Computer Methods in Applied Mechanics and Engineering*, 186, 311–338.
- Deb, K. (2001). *Multi-Objective Optimization Using Evolutionary Algorithms*. Wiley.
- Haftka, R. T., & Gürdal, Z. (1992). *Elements of Structural Optimization* (3rd ed.). Kluwer Academic Publishers.

The automated tests include two reference-scale regression checks (pressure vessel and welded beam), equation-shape/finite-value checks for every built-in problem, constraint handling tests, solver integration, NSGA-II smoke tests and custom-expression safety tests. This is not a substitute for a full independent validation of every formulation against a trusted engineering solver or a complete set of published optima.
