# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-BD794092DA3B7CC1

from __future__ import annotations

from typing import Any

ALGORITHM_CATALOG: dict[str, dict[str, Any]] = {
    "RandomSearch": {
        "name": "Random Search",
        "family": "baseline",
        "role": "software smoke-test baseline",
        "description": (
            "Samples candidate solutions uniformly from the bounded search domain. "
            "It is intentionally retained as a simple pipeline baseline, not as a "
            "competitive research optimizer."
        ),
        "equation": "xᵗ ~ Uniform(lower_bound, upper_bound);  x_best = argmin f(xᵗ)",
        "update_rule": (
            "Each evaluation draws a fresh independent point from the box-constrained "
            "search domain. The incumbent is replaced only when the new objective value is lower."
        ),
        "pseudocode": [
            "Initialize the best-so-far solution.",
            "Until the objective-evaluation budget is exhausted:",
            "  Sample x uniformly from the search bounds.",
            "  Evaluate f(x) and update the incumbent if improved.",
            "Return the best solution found.",
        ],
        "complexity": "O(D) sampling work per objective evaluation, excluding objective cost.",
        "parameters": [],
        "scientific_note": (
            "A transparent smoke-test and elementary baseline. Do not present it as a "
            "state-of-the-art or competitive optimizer."
        ),
    },
    "PSO": {
        "name": "Particle Swarm Optimization (PSO)",
        "family": "swarm",
        "role": "population-based baseline",
        "description": (
            "Canonical global-best particle swarm optimization with linearly decreasing "
            "inertia. Particles combine momentum, personal-best attraction and global-best attraction."
        ),
        "equation": (
            "vᵢ(t+1) = ω(t)vᵢ(t) + c₁r₁(pᵢ−xᵢ(t)) + c₂r₂(g−xᵢ(t)); "
            "xᵢ(t+1) = clip(xᵢ(t)+vᵢ(t+1), lower, upper)"
        ),
        "update_rule": (
            "Update velocity using inertia, the particle's personal best and the swarm's global best; "
            "move the particle, clip it to the search bounds, evaluate it and update personal/global bests."
        ),
        "pseudocode": [
            "Initialize particle positions and velocities inside the search domain.",
            "Evaluate all particles; set personal bests and the global best.",
            "While the objective-evaluation budget remains:",
            "  Decrease inertia linearly from inertia_start to inertia_end.",
            "  For each particle, update velocity and position.",
            "  Clip the new position to the variable bounds and evaluate it.",
            "  Update personal and global bests when improved.",
            "Return the global best solution found.",
        ],
        "complexity": "O(ND) swarm-update work per iteration, excluding objective cost.",
        "scientific_note": (
            "The current implementation is a canonical global-best PSO baseline with linearly "
            "decreasing inertia; it is not a claim to cover every PSO variant."
        ),
        "parameters": [
            {"key": "population_size", "label": "Population size", "type": "integer", "default": 30, "min": 2, "max": 1000, "step": 1, "description": "Number of particles."},
            {"key": "inertia_start", "label": "Initial inertia (ω₀)", "type": "number", "default": 0.9, "min": 0.0, "max": 1.5, "step": 0.05, "description": "Inertia coefficient at the beginning of the run."},
            {"key": "inertia_end", "label": "Final inertia (ω₁)", "type": "number", "default": 0.4, "min": 0.0, "max": 1.5, "step": 0.05, "description": "Inertia coefficient at the end; must not exceed initial inertia."},
            {"key": "cognitive", "label": "Cognitive coefficient (c₁)", "type": "number", "default": 2.0, "min": 0.0, "max": 10.0, "step": 0.1, "description": "Weight of attraction toward each particle's personal best."},
            {"key": "social", "label": "Social coefficient (c₂)", "type": "number", "default": 2.0, "min": 0.0, "max": 10.0, "step": 0.1, "description": "Weight of attraction toward the swarm's global best."},
        ],
    },
    "DE": {
        "name": "Differential Evolution (DE/rand/1/bin)",
        "family": "evolutionary",
        "role": "population-based baseline",
        "description": (
            "Differential Evolution using rand/1 mutation, binomial crossover and greedy "
            "one-to-one selection."
        ),
        "equation": (
            "vᵢ = xᵣ₁ + F(xᵣ₂−xᵣ₃);  "
            "uᵢⱼ = vᵢⱼ if randⱼ ≤ CR or j=j_rand, else xᵢⱼ;  "
            "xᵢ(t+1) = uᵢ if f(uᵢ) ≤ f(xᵢ), else xᵢ"
        ),
        "update_rule": (
            "Choose three distinct population members other than the target, create a mutant "
            "with the rand/1 strategy, apply binomial crossover with at least one mutant coordinate, "
            "then greedily keep the trial if it is no worse than the target."
        ),
        "pseudocode": [
            "Initialize a population uniformly inside the search bounds.",
            "Evaluate every individual and record the current best.",
            "While the objective-evaluation budget remains:",
            "  For each target individual xᵢ:",
            "    Select distinct r₁, r₂, r₃ different from i.",
            "    Mutate: v = xᵣ₁ + F(xᵣ₂ − xᵣ₃), then clip to bounds.",
            "    Binomial crossover creates trial u; force at least one mutant coordinate.",
            "    Evaluate u and replace xᵢ if the trial is no worse.",
            "Return the best individual found.",
        ],
        "complexity": "O(ND) population-update work per generation, excluding objective cost.",
        "scientific_note": (
            "The current implementation is specifically DE/rand/1/bin with clipping and greedy "
            "selection. Other mutation/crossover strategies are not implied."
        ),
        "parameters": [
            {"key": "population_size", "label": "Population size", "type": "integer", "default": 30, "min": 4, "max": 1000, "step": 1, "description": "Number of individuals; DE/rand/1 needs at least four."},
            {"key": "differential_weight", "label": "Differential weight (F)", "type": "number", "default": 0.5, "min": 0.0001, "max": 2.0, "step": 0.05, "description": "Scales the difference vector used in mutation."},
            {"key": "crossover_rate", "label": "Crossover rate (CR)", "type": "number", "default": 0.9, "min": 0.0, "max": 1.0, "step": 0.05, "description": "Probability of inheriting a coordinate from the mutant, with one forced coordinate."},
        ],
    },
}


def parameter_defaults(base_algorithm: str) -> dict[str, int | float]:
    try:
        specs = ALGORITHM_CATALOG[base_algorithm]["parameters"]
    except KeyError as exc:
        raise ValueError(f"Unsupported algorithm base: {base_algorithm}") from exc
    return {item["key"]: item["default"] for item in specs}


def normalize_parameters(base_algorithm: str, values: dict[str, Any]) -> dict[str, int | float]:
    """Validate a safe, typed parameter set; never accepts executable source code."""
    defaults = parameter_defaults(base_algorithm)
    unknown = sorted(set(values) - set(defaults))
    if unknown:
        raise ValueError(f"unsupported parameters for {base_algorithm}: {', '.join(unknown)}")

    normalized: dict[str, int | float] = dict(defaults)
    specs = {item["key"]: item for item in ALGORITHM_CATALOG[base_algorithm]["parameters"]}
    for key, raw in values.items():
        spec = specs[key]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise ValueError(f"{key} must be numeric")
        value = float(raw)
        if not (float(spec["min"]) <= value <= float(spec["max"])):
            raise ValueError(f"{key} must be between {spec['min']} and {spec['max']}")
        if spec["type"] == "integer":
            if not value.is_integer():
                raise ValueError(f"{key} must be an integer")
            normalized[key] = int(value)
        else:
            normalized[key] = value

    if base_algorithm == "PSO" and normalized["inertia_end"] > normalized["inertia_start"]:
        raise ValueError("inertia_end must be <= inertia_start")
    return normalized


def algorithm_record(base_algorithm: str) -> dict[str, Any]:
    item = ALGORITHM_CATALOG[base_algorithm]
    return {
        "id": base_algorithm,
        "name": base_algorithm,
        "display_name": item["name"],
        "base_algorithm": base_algorithm,
        "family": item["family"],
        "role": item["role"],
        "description": item["description"],
        "equation": item["equation"],
        "update_rule": item["update_rule"],
        "pseudocode": list(item["pseudocode"]),
        "complexity": item["complexity"],
        "scientific_note": item["scientific_note"],
        "parameters": [dict(param, value=param["default"]) for param in item["parameters"]],
        "is_custom": False,
    }
