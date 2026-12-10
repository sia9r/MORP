# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-BD794092DA3B7CC1

from __future__ import annotations

from typing import Any

from metaheuristic_lab.metadata import (
    algorithm_capabilities,
    algorithm_tags,
    validate_parameter_schema,
)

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

    "GWO": {
        "name": "Grey Wolf Optimizer (GWO)",
        "family": "swarm",
        "role": "population-based metaheuristic",
        "description": "A pack-based optimizer in which alpha, beta and delta wolves guide the remaining agents.",
        "equation": "X(t+1) = (X₁ + X₂ + X₃)/3;  Xⱼ = X_leader − Aⱼ·|Cⱼ·X_leader − X|;  a: 2 → 0",
        "update_rule": "The three best wolves act as leaders. Three candidate positions are calculated from the alpha, beta and delta wolves and averaged; the control coefficient a decreases linearly.",
        "pseudocode": [
            "Initialize a population of wolves inside the variable bounds.",
            "Evaluate all wolves and identify alpha, beta and delta leaders.",
            "Decrease control parameter a linearly from 2 to 0.",
            "For each wolf, compute three leader-guided candidate positions.",
            "Average the three candidates and clip to the bounds.",
            "Evaluate the new position and update the best-so-far record.",
            "Return the best solution observed during the run.",
        ],
        "complexity": "O(ND) position updates per iteration, excluding objective cost.",
        "scientific_note": "This is the canonical GWO position-update scheme with alpha/beta/delta leadership. The implementation retains a global best-so-far record and enforces the exact NFE budget.",
        "parameters": [
            {"key": "population_size", "label": "Number of wolves", "type": "integer", "default": 30, "min": 3, "max": 1000, "step": 1, "description": "Population size; at least three leaders are required."},
        ],
    },
    "WOA": {
        "name": "Whale Optimization Algorithm (WOA)",
        "family": "swarm",
        "role": "population-based metaheuristic",
        "description": "A population-based optimizer alternating encircling, random search and logarithmic-spiral movement.",
        "equation": "D = |C·X* − X|;  X(t+1)=X*−A·D (encircling);  X(t+1)=D′eᵇˡcos(2πl)+X* (spiral)",
        "update_rule": "A probability selects encircling/search or spiral movement. The coefficient a decreases linearly from 2 to 0, transitioning from exploration toward exploitation.",
        "pseudocode": [
            "Initialize whale positions and evaluate the population.",
            "Store the best position found so far.",
            "Decrease control parameter a linearly from 2 to 0.",
            "For each whale, draw p and update using encircling/search or spiral movement.",
            "Clip the new position to the variable bounds and evaluate it.",
            "Update the best-so-far solution and continue to the NFE budget.",
            "Return the best solution observed during the run.",
        ],
        "complexity": "O(ND) position updates per iteration, excluding objective cost.",
        "scientific_note": "This implementation follows the canonical WOA encircling, random-whale search and spiral equations. Boundary handling is clipping and the global best is retained across all evaluations.",
        "parameters": [
            {"key": "population_size", "label": "Number of whales", "type": "integer", "default": 30, "min": 2, "max": 1000, "step": 1, "description": "Number of candidate solutions."},
            {"key": "spiral_constant", "label": "Spiral constant (b)", "type": "number", "default": 1.0, "min": 0.0001, "max": 10.0, "step": 0.05, "description": "Shape parameter of the logarithmic spiral."},
        ],
    },
    "ABC": {
        "name": "Artificial Bee Colony (ABC)",
        "family": "swarm",
        "role": "population-based metaheuristic",
        "description": "A food-source search method with employed-bee, onlooker-bee and scout-bee phases.",
        "equation": "vᵢⱼ = xᵢⱼ + φᵢⱼ(xᵢⱼ − xₖⱼ),  φ ∈ [−1,1]; greedy replacement",
        "update_rule": "Employed bees perturb one coordinate relative to another source; onlookers select sources by fitness-derived probabilities; abandoned sources are reinitialized by scouts.",
        "pseudocode": [
            "Initialize food sources and evaluate them.",
            "Employed phase: perturb one coordinate of each source using another source.",
            "Keep an improved candidate; otherwise increment its trial counter.",
            "Onlooker phase: sample sources according to objective-based selection probabilities and apply the same neighbourhood move.",
            "Scout phase: reinitialize sources whose trial counter reaches the abandonment limit.",
            "Update the best-so-far solution and continue to the NFE budget.",
            "Return the best food source observed.",
        ],
        "complexity": "O(ND) storage and O(ND) candidate work per colony cycle, excluding objective cost.",
        "scientific_note": "This is an employed/onlooker/scout ABC variant. Selection probabilities use stable shifted objective values so minimization works for negative as well as positive objective functions.",
        "parameters": [
            {"key": "population_size", "label": "Food sources", "type": "integer", "default": 30, "min": 2, "max": 1000, "step": 1, "description": "Number of food sources (and employed bees)."},
            {"key": "abandonment_limit", "label": "Abandonment limit", "type": "integer", "default": 100, "min": 1, "max": 100000, "step": 1, "description": "Number of unsuccessful trials before a source is reinitialized."},
        ],
    },
    "GA": {
        "name": "Real-coded Genetic Algorithm (GA)",
        "family": "evolutionary",
        "role": "population-based metaheuristic",
        "description": "A bounded real-coded genetic algorithm with elitism, tournament selection, BLX-alpha crossover and Gaussian mutation.",
        "equation": "x_child ∼ U([min(p₁,p₂)−αΔ, max(p₁,p₂)+αΔ]);  x′ⱼ = xⱼ + N(0,(σ·rangeⱼ)²)",
        "update_rule": "The current best individual is retained as an elite. Parents are selected by tournament; BLX-alpha generates offspring and coordinate-wise Gaussian mutation introduces variation.",
        "pseudocode": [
            "Initialize and evaluate a real-valued population.",
            "Copy the current best individual to the next generation (elitism).",
            "Select parents using tournament selection.",
            "Apply BLX-alpha crossover with the configured probability.",
            "Apply coordinate-wise Gaussian mutation with the configured probability.",
            "Clip and evaluate each offspring until the NFE budget is exhausted.",
            "Return the best solution observed during the run.",
        ],
        "complexity": "O(ND) variation work per generation, excluding objective cost.",
        "scientific_note": "This is a specific real-coded GA design, not a binary GA or a claim that all GA operator variants are implemented. The operator choices and settings are archived in result metadata.",
        "parameters": [
            {"key": "population_size", "label": "Population size", "type": "integer", "default": 30, "min": 2, "max": 1000, "step": 1, "description": "Number of individuals."},
            {"key": "crossover_rate", "label": "Crossover rate", "type": "number", "default": 0.9, "min": 0.0, "max": 1.0, "step": 0.05, "description": "Probability of applying BLX-alpha crossover."},
            {"key": "mutation_rate", "label": "Mutation rate", "type": "number", "default": 0.05, "min": 0.0, "max": 1.0, "step": 0.01, "description": "Per-coordinate probability of Gaussian mutation."},
            {"key": "mutation_sigma", "label": "Mutation scale (σ)", "type": "number", "default": 0.1, "min": 0.0, "max": 2.0, "step": 0.01, "description": "Gaussian standard deviation as a fraction of each coordinate's search range."},
            {"key": "blend_alpha", "label": "BLX-alpha (α)", "type": "number", "default": 0.5, "min": 0.0, "max": 2.0, "step": 0.05, "description": "Expansion factor of the parent interval used by BLX-alpha."},
        ],
    },
    "SA": {
        "name": "Simulated Annealing (SA)",
        "family": "trajectory",
        "role": "single-solution metaheuristic",
        "description": "A single-solution stochastic search using Gaussian proposals and geometric temperature cooling.",
        "equation": "P(accept) = 1 if Δf≤0, otherwise exp(−Δf/T);  Tₖ₊₁ = ρTₖ",
        "update_rule": "A Gaussian neighbour is sampled around the current solution. Improving moves are accepted; worsening moves are accepted with a Boltzmann probability controlled by the geometrically cooled temperature.",
        "pseudocode": [
            "Sample and evaluate an initial solution.",
            "Set the initial temperature.",
            "Until the NFE budget is exhausted, sample a bounded Gaussian neighbour.",
            "Accept improving moves; accept worsening moves with probability exp(−Δf/T).",
            "Reduce temperature by the geometric cooling rate.",
            "Track the best solution separately from the current state.",
            "Return the best solution observed during the run.",
        ],
        "complexity": "O(D) proposal work per objective evaluation, excluding objective cost.",
        "scientific_note": "This is a bounded Gaussian-neighbour simulated annealing implementation with geometric cooling. Temperature parameters are scale-sensitive and should be tuned for the objective's magnitude.",
        "parameters": [
            {"key": "initial_temperature", "label": "Initial temperature", "type": "number", "default": 1.0, "min": 0.00000001, "max": 100000000.0, "step": 0.1, "description": "Starting temperature for probabilistic acceptance."},
            {"key": "cooling_rate", "label": "Cooling rate (ρ)", "type": "number", "default": 0.995, "min": 0.0001, "max": 0.999999, "step": 0.001, "description": "Geometric temperature multiplier per evaluation."},
            {"key": "step_scale", "label": "Neighbourhood scale", "type": "number", "default": 0.1, "min": 0.00001, "max": 2.0, "step": 0.01, "description": "Gaussian proposal standard deviation as a fraction of the variable range."},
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
    schema = validate_parameter_schema(item["parameters"], source=f"built-in algorithm {base_algorithm}")
    population_specs = [spec for spec in schema if spec["key"] == "population_size"]
    population_based = bool(population_specs)
    minimum_population_size = (
        int(population_specs[0].get("min", 1)) if population_specs else 1
    )
    capabilities = algorithm_capabilities(parameter_schema=schema)
    capabilities.update({
        "population_based": population_based,
        "minimum_population_size": minimum_population_size,
    })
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
        "parameters": [dict(param, value=param["default"]) for param in schema],
        "parameter_schema": [dict(param) for param in schema],
        "tags": algorithm_tags(
            family=item["family"],
            source="builtin",
            population_based=population_based,
        ),
        "capabilities": capabilities,
        "is_custom": False,
        "source": "builtin",
    }
