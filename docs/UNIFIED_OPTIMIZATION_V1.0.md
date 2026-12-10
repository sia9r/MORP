<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-UNIFIED-OPTIMIZATION-V100-0001 -->

# MORP v1.0.0 — Unified Optimization and Pareto Quality Layer

## Scope

This release integrates the existing experiment, engineering, plugin, workflow, reporting and statistical modules under the v1.0.0 release identity. The generalized engineering problem contract supports bounded real, integer, binary and stepped-discrete variables; multiple named minimization objectives; and constraints declared as `le`, `ge` or `eq` with scaling and tolerance.

## Multiobjective execution

NSGA-II remains the implemented multiobjective evolutionary solver. It uses feasibility-first constraint domination: feasible solutions outrank infeasible solutions; among infeasible solutions, lower normalized total constraint violation is preferred; feasible solutions are compared by Pareto dominance. The returned nondominated set is from the final population and is not a proof of global Pareto optimality.

Binary decision variables use uniform crossover and bit-flip mutation. Other declared variable kinds use bounded simulated binary crossover and polynomial mutation, then pass through their variable-specific repair function. Integer and stepped-discrete search is therefore repair-based, not a specialized combinatorial evolutionary operator.

## API

- `POST /api/v1/optimization/multiobjective/run`: execute NSGA-II against a registered or saved custom engineering problem. Existing `/api/v1/engineering/multiobjective/run` remains supported. Optional `reference_point` attaches hypervolume to the archived result. Objective order is returned explicitly.
- `POST /api/v1/optimization/multiobjective/metrics`: evaluate a supplied objective-space approximation set. Request fields: `approximation`, optional `reference_point`, optional `reference_front`, `seed`, and `samples`.

## Indicators

- Hypervolume: exact for one and two objectives; seeded Monte-Carlo for three or more objectives. The Monte-Carlo response includes sample count, seed, standard error and an approximate 95% interval. The reference point must be strictly worse than every approximation point.
- GD and IGD: mean nearest-neighbour Euclidean distance in objective space, respectively approximation-to-reference and reference-to-approximation.
- Additive epsilon: unary additive epsilon indicator for minimization.
- Coverage: `C(A,B)`, the fraction of points in B weakly dominated by at least one point in A.
- Spacing: sample standard deviation of nearest-neighbour Euclidean distances on the nondominated approximation.

GD, IGD, epsilon and coverage are omitted unless the caller provides a reference front. The API does not manufacture a reference front or claim global optimality. Metrics use raw objective scales; users should normalize objectives deliberately when scales are incommensurate and document that transformation.

## Reproducibility and interpretation

Monte-Carlo hypervolume is deterministic for a fixed approximation, reference point, seed and sample count. It is an estimate, not an exact value. The archived NSGA-II run retains seed, NFE, parameters, returned front and explicit objective order. Reference-front quality indicators describe agreement with the caller-supplied reference only.

## Known limits

- The release does not bundle CEC competition datasets or certify third-party providers.
- NSGA-II is the implemented multiobjective algorithm; the plugin architecture remains the extension path for additional multiobjective solvers.
- Discrete and integer variables use continuous variation followed by repair, not domain-specific combinatorial operators.
- No true reference Pareto front is assumed for built-in engineering cases unless explicitly provided by the user.
- Full browser end-to-end testing and external CI require a configured frontend dependency environment and CI runner.
