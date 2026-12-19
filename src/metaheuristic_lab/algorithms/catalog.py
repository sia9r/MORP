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
    "HSO": {
        "name": "Holistic Swarm Optimization (HSO)",
        "family": "swarm", "role": "PySOA paper comparator",
        "description": "Whole-population RMS displacement with simulated-annealing acceptance and adaptive mutation.",
        "equation": "cᵢ = (RMS(f) − fᵢ)/Σ|RMS(f) − fⱼ|; xᵢ′ = xᵢ + αΣⱼwⱼcⱼ(xⱼ−xᵢ)",
        "update_rule": "Apply author-code displacement, accept improvements or temperature-weighted worsening moves, then mutate with a linearly changing rate and step size.",
        "pseudocode": ["Initialize population and evaluate it.", "Compute RMS-based coefficients from population fitness.", "Generate whole-population displacement for each agent.", "Apply simulated-annealing acceptance using cooling temperature.", "Apply adaptive mutation and repeat until NFE budget is exhausted."],
        "complexity": "O(N²D) per generation in the direct whole-population displacement implementation.",
        "scientific_note": "Ported from the HSO author repository. PySOA Table 4 settings are exposed. MATLAB parity and exact source revision are still pending; do not treat as parity-certified.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":1000,"step":1,"description":"Number of search agents."},
            {"key":"alpha","label":"Displacement scale (alpha)","type":"number","default":3.0,"min":0.0,"max":20.0,"step":0.1,"description":"Scale of whole-population displacement."},
            {"key":"initial_temperature","label":"Initial temperature","type":"number","default":10000.0,"min":0.001,"max":1000000.0,"step":1.0,"description":"Initial simulated-annealing temperature."},
            {"key":"cooling_rate","label":"Cooling rate","type":"number","default":0.995,"min":0.0001,"max":1.0,"step":0.0001,"description":"Geometric temperature cooling factor."},
            {"key":"initial_mutation_rate","label":"Initial mutation rate","type":"number","default":0.5,"min":0.0,"max":1.0,"step":0.01,"description":"Mutation probability at the start."},
            {"key":"final_mutation_rate","label":"Final mutation rate","type":"number","default":0.1,"min":0.0,"max":1.0,"step":0.01,"description":"Mutation probability at the end."},
            {"key":"initial_mutation_step","label":"Initial mutation step","type":"number","default":0.3,"min":0.0,"max":10.0,"step":0.01,"description":"Mutation scale at the start."},
            {"key":"final_mutation_step","label":"Final mutation step","type":"number","default":0.1,"min":0.0,"max":10.0,"step":0.01,"description":"Mutation scale at the end."},
        ],
    },
    "BPBO": {
        "name": "Birds of Prey-Based Optimization (BPBO)",
        "family": "swarm", "role": "PySOA paper comparator",
        "description": "Individual hunting, group hunting, competition with the weakest agent, and relocation.",
        "equation": "Xᵢ′=Xᵢ+r⊙(Xprey−KXᵢ); Xᵢ′=Xmean+r⊙(Xprey−KXmean); relocation uses Xmin+r⊙(Xmax−Xmin).",
        "update_rule": "With probability Pi select a prey-finding hunting move; otherwise relocate. Hunting move K is sampled from {1,2}; greedy selection retains improvements.",
        "pseudocode": ["Initialize population and identify prey/worst agents.", "For each agent, draw whether prey is found using Pi.", "If found, randomly apply individual, group, or weakest-agent hunting.", "Otherwise apply relocation move.", "Evaluate, greedily replace, and update best until NFE is exhausted."],
        "complexity": "O(ND) per generation, excluding objective cost.",
        "scientific_note": "Paper-derived from BPBO Eqs. (1)-(5); author MATLAB BPBO.m is listed on MATLAB Central but its viewer is not text-accessible in this session. The interpretation of Pi as prey-finding probability must be checked against the author's MATLAB file before certification.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":3,"max":1000,"step":1,"description":"Number of birds of prey."},
            {"key":"finding_probability","label":"Prey-finding probability (Pi)","type":"number","default":0.7,"min":0.0,"max":1.0,"step":0.01,"description":"Probability that a hunting phase finds prey; value from PySOA Table 4."},
        ],
    },
    "DMOA": {
        "name": "Dwarf Mongoose Optimization Algorithm (DMOA)",
        "family": "swarm", "role": "PySOA paper comparator",
        "description": "Alpha-group foraging, sleeping-mound scouting, and babysitter exchange.",
        "equation": "Xᵢ′=Xᵢ+φ·peep; SMᵢ=(fᵢ′−fᵢ)/max(|fᵢ′|,|fᵢ|); CF=(1−t/T)^(2t/T).",
        "update_rule": "Forage with the alpha group, calculate sleeping-mound changes, exchange stagnant members with babysitters, and update scouts using collective-volitive movement.",
        "pseudocode": ["Initialize population; reserve Nb babysitters and N−Nb active members.", "Update active members using the alpha-group foraging rule.", "Compute sleeping-mound changes and their mean.", "Exchange stagnant agents with babysitters after the prescribed limit.", "Update scouts using CF and the movement vector; retain best solution."],
        "complexity": "O(ND) per generation, excluding objective cost.",
        "scientific_note": "Paper-derived candidate. The published M vector is ambiguous and available MATLAB/MEALPY implementations differ; current implementation uses an explicitly documented weighted-centroid interpretation. It is not a certified reproduction of the PySOA comparator yet.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":5,"max":1000,"step":1,"description":"Total number of mongooses."},
            {"key":"babysitters","label":"Babysitters (Nb)","type":"integer","default":3,"min":1,"max":100,"step":1,"description":"Number of babysitters, set to 3 in PySOA Table 4."},
            {"key":"peep","label":"Alpha vocalization (peep)","type":"number","default":2.0,"min":0.01,"max":10.0,"step":0.1,"description":"Original DMOA source default; verify against the exact MATLAB source used by PySOA."},
        ],
    },
    "SO": {
        "name": "Snake Optimizer (SO)",
        "family": "swarm", "role": "PySOA paper comparator",
        "description": "Original Snake Optimizer with food scarcity, temperature, fight and mating modes.",
        "equation": "Temp=exp(−t/T); Q=0.5·exp((t−T)/T); mode selection follows Q, Temp and random fight/mating selection.",
        "update_rule": "Split the population into male/female groups; use exploration when food is scarce, food-following in hot conditions, and fight/mating moves in cold conditions.",
        "pseudocode": ["Initialize snakes and split into male/female groups.", "Compute Temp and Q at each iteration.", "If Q<0.25, perform exploration.", "Else if Temp>0.6, move toward food.", "Else choose fight when rand>0.6, otherwise mating; optionally hatch eggs and replace worst male/female."],
        "complexity": "O(ND) per iteration, excluding objective cost.",
        "scientific_note": "Original SO equations, not an improved/modified variant. The paper's male ratio range is exposed. Exact Table 4 interpretation and MATLAB parity still need confirmation.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":4,"max":1000,"step":1,"description":"Total number of snakes."},
            {"key":"male_ratio","label":"Male ratio (r)","type":"number","default":0.5,"min":0.3,"max":0.7,"step":0.01,"description":"Male fraction; range reported in PySOA Table 4."},
        ],
    },
    "HO": {
        "name": "Hippopotamus Optimization (HO)", "family": "swarm", "role": "PySOA paper comparator",
        "description": "Three-phase HO: herd exploration, defense against predators, and local escape.",
        "equation": "Phase 1: X′=X+r(D−I·X); Phase 2: Lévy·Predator + c/(d−e cos(l))·distance⁻¹; Phase 3: local bounded escape.",
        "update_rule": "Apply the author MATLAB HO.m's two candidate moves to the first half, predator-defense move to the second half, then local escape to all agents; greedily retain improvements.",
        "pseudocode": ["Initialize an even-sized population and evaluate it.", "For the first half, generate and test two herd-position candidates.", "For the second half, sample and evaluate a predator, then test a Lévy defense candidate.", "For every agent, generate a shrinking local escape candidate.", "Retain improvements and stop at the exact NFE budget."],
        "complexity": "O(ND) update work per full iteration, with approximately 3N objective evaluations per iteration.",
        "scientific_note": "Translated from the public author MATLAB HO.m and cross-checked against Amiri et al. (2024), DOI 10.1038/s41598-024-54910-3. Exact NFE stopping is a MORP adaptation; MATLAB parity remains pending.",
        "parameters": [{"key":"population_size","label":"Population size","type":"integer","default":30,"min":4,"max":1000,"step":1,"description":"Number of hippopotamuses; MORP assigns an odd extra member to the defense half."}, {"key":"levy_beta","label":"Lévy index (beta)","type":"number","default":1.5,"min":0.1,"max":1.99,"step":0.05,"description":"Lévy-flight exponent used in predator defense."}],
    },
    "MSA": {
        "name": "Mantis Search Algorithm (MSA)", "family": "swarm", "role": "PySOA paper comparator",
        "description": "Original MSA with pursuer/ambush search, attack, and sexual-cannibalism operators.",
        "equation": "F=(t mod (T/2))/(T/2); pursuer uses Lévy/normal steps; attack uses strike velocity Vs=1/(1+exp(l·rho)); cannibalism uses Pc.",
        "update_rule": "Choose exploration or attack with p; in exploration choose pursuer or ambush using F; update a length-one archive on improvements; optionally apply sexual cannibalism with Pc.",
        "pseudocode": ["Initialize mantises and a length-one external archive.", "Choose search or attack with probability p.", "Search: choose pursuer or ambush according to F and update the archive.", "Attack: apply differential move, strike move, or archive-based escape according to failure probability.", "With probability Pc, apply the sexual-cannibalism update; retain improvements."],
        "complexity": "O(ND) population updates per iteration, excluding Lévy sampling and objective evaluations.",
        "scientific_note": "Independent Python implementation from the original MSA equations reproduced in the 2026 IMSA paper's description of the original method, cross-checked with the original 2023 MSA paper. It is not a port of the author's MATLAB archive; vector/scalar notation is interpreted as documented in the source notes. Parity pending.",
        "parameters": [{"key":"population_size","label":"Population size","type":"integer","default":30,"min":4,"max":1000,"step":1,"description":"Number of mantis agents."}, {"key":"archive_length","label":"Archive length (A)","type":"number","default":1.0,"min":1.0,"max":1.0,"step":1.0,"description":"Length-one archive specified by the PySOA comparator table."}, {"key":"strike_failure","label":"Initial strike failure (a)","type":"number","default":0.5,"min":0.0,"max":1.0,"step":0.05,"description":"Failure probability decreases linearly to zero."}, {"key":"gravity_rate","label":"Strike gravity rate (rho)","type":"number","default":6.0,"min":0.1,"max":20.0,"step":0.1,"description":"Gravitational acceleration rate in strike velocity."}, {"key":"exploration_probability","label":"Search-stage probability (p)","type":"number","default":0.5,"min":0.0,"max":1.0,"step":0.05,"description":"Probability of selecting the exploration/search stage."}, {"key":"sexual_cannibalism_probability","label":"Sexual cannibalism probability (Pc)","type":"number","default":0.2,"min":0.0,"max":1.0,"step":0.05,"description":"Probability of applying the sexual-cannibalism stage."}],
    },
    "POA": {
        "name": "Pelican Optimization Algorithm (POA)", "family": "swarm", "role": "PySOA paper comparator",
        "description": "Original POA with random prey approach and water-surface exploitation.",
        "equation": "X′=X+rand·(p−I·X) if prey is better, else X+rand·(X−p); exploitation X′=X+R(t)(1−t/T)(2rand−1)X.",
        "update_rule": "Generate a random prey and evaluate it; each pelican greedily tests an exploration candidate and then an exploitation candidate.",
        "pseudocode": ["Initialize pelicans and evaluate them.", "Generate and evaluate a random prey position.", "For each pelican, apply the prey-approach exploration equation and greedy selection.", "Apply water-surface exploitation with a linearly decaying coefficient and greedy selection.", "Repeat until NFE is exhausted."],
        "complexity": "O(ND) update work per iteration; approximately 2N+1 objective evaluations per iteration.",
        "scientific_note": "Equations are based on Trojovský & Dehghani (2022), DOI 10.3390/s22030855. PySOA Table 4's exploitation coefficient schedule (0.2 to 0) differs from the original paper's constant R=0.2; the implementation follows the PySOA comparator table and records this difference. MATLAB parity pending.",
        "parameters": [{"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":1000,"step":1,"description":"Number of pelican agents."}, {"key":"exploitation_start","label":"Initial exploitation coefficient","type":"number","default":0.2,"min":0.0,"max":2.0,"step":0.05,"description":"PySOA Table 4 starting coefficient."}, {"key":"exploitation_end","label":"Final exploitation coefficient","type":"number","default":0.0,"min":0.0,"max":2.0,"step":0.05,"description":"PySOA Table 4 ending coefficient."}],
    },
    "GFA": {
        "name": "Gyro Fireworks Algorithm (GFA)", "family": "physics", "role": "PySOA paper comparator",
        "description": "Four-stage gyro-fireworks search using expanding/shrinking spirals, collision pop-off, and aggregation.",
        "equation": "Lévy + spiral sparks; collision pop-off (Eqs. 9-11); aggregation (Eqs. 12-14); shrinking spiral (Eqs. 15-16).",
        "update_rule": "Use expanding spiral in the opening stage, collision pop-off/aggregation in stage two, global-best aggregation in stage three, and contracting spiral in the final stage.",
        "pseudocode": ["Initialize firework positions and personal/global bests.", "Opening stage: apply Lévy flight and expanding spiral sparks.", "Stage two: select collision pop-off or aggregation.", "Stage three: apply three-branch collision aggregation around the global best.", "Final stage: apply a shrinking spiral around personal bests; greedily update records."],
        "complexity": "O(ND) per generation in MORP's one-spark-per-agent NFE adaptation; the paper's multi-spark formulation can require more evaluations.",
        "scientific_note": "Paper-derived from Wang (2024), AIP Advances 14, 085210, DOI 10.1063/5.0213886 (CC BY 4.0). PySOA Table 4 lists FWA-like m/Smin/Smax/Amax/Amin parameters that do not match the cited GFA paper's alpha/beta/u/tau settings. This implementation follows the cited GFA paper and records the comparator-table inconsistency. MATLAB parity pending.",
        "parameters": [{"key":"population_size","label":"Population size","type":"integer","default":30,"min":3,"max":1000,"step":1,"description":"Number of gyro fireworks."}, {"key":"sparks_per_firework","label":"Spiral spark index range","type":"integer","default":50,"min":1,"max":500,"step":1,"description":"Controls the spark-index/radius schedule; MORP evaluates one candidate per agent per generation."}, {"key":"levy_beta","label":"Lévy index (beta)","type":"number","default":1.5,"min":0.1,"max":1.99,"step":0.05,"description":"Lévy-flight exponent."}, {"key":"spiral_alpha","label":"Spiral expansion factor (alpha)","type":"number","default":10.0,"min":0.1,"max":100.0,"step":0.5,"description":"Spiral Gaussian perturbation scale."}, {"key":"radius_tau","label":"Radius divisor (tau)","type":"number","default":100.0,"min":1.0,"max":10000.0,"step":1.0,"description":"Maximum spiral radius divisor."}],
    },
    "KLA": {
        "name": "Kirchhoff's Law Algorithm (KLA)", "family": "physics", "role": "PySOA paper comparator",
        "description": "Parameter-light KCL-inspired optimizer with objective-dependent branch resistances and current-flow updates.",
        "equation": "DeltaX_i = sum_j (X_j-X_i)/R_ij; X_i,new = X_i + DeltaX_i, with objective-dependent resistance and direction sign.",
        "update_rule": "Connect each node to three randomly selected nodes, derive branch resistances from relative objective values, sum current-flow vectors, then greedily accept improvements.",
        "pseudocode": ["Initialize the nodal-voltage population and evaluate it.", "For each node, select three other nodes as electrical branches.", "Compute objective-dependent resistance and branch current for each connection.", "Sum current vectors according to KCL to form a candidate update.", "Clip, evaluate, greedily accept, and update the best solution."],
        "complexity": "O(ND) per generation with three branches per node; the paper's full resistance-matrix analysis is O(N²).",
        "scientific_note": "Paper-derived from Ghasemi et al. (2025), DOI 10.1007/s10462-025-11289-5. The OCR-extracted Eq. (5)-(7) is partially ambiguous; the Python code records its resistance/current interpretation explicitly and is not certified against author KLA.m yet.",
        "parameters": [{"key":"population_size","label":"Population size","type":"integer","default":30,"min":4,"max":1000,"step":1,"description":"Number of circuit nodes/search agents; KLA has no additional control parameter."}],
    },
    "PySOA": {
        "name": "PySOA — Python Snake Optimization Algorithm", "family": "bio-inspired", "role": "focal research algorithm",
        "description": "Published Snake Optimization Algorithm with MATLAB-reference operation order and uniform-random initialization.",
        "equation": "Source implementation: temperature decay, pheromone, eyesight, infrared radiation and hidden-state coordinate updates.",
        "update_rule": "Evaluate the current population, compute best-so-far distances and update each coordinate using the source MATLAB sensory/pheromone/infrared rules.",
        "pseudocode": ["Initialize the population uniformly inside bounds (original initialization.m).", "Evaluate the current population and update the best solution.", "Compute temperature-dependent pheromone and sensory/infrared quantities.", "Update each coordinate according to the binary hidden state and source update equations.", "Repeat evaluation/update until the exact NFE budget is exhausted."],
        "complexity": "O(ND) coordinate updates per generation, excluding objective evaluation.",
        "scientific_note": "Port of the public MATLAB reference files supplied for PySOA, DOI 10.1007/s10586-026-05958-5. NumPy RNG is not bit-for-bit MATLAB RNG-compatible. Source-code discrepancies (32 μm vs paper remark 30 μm; coordinate-wise distance) are documented in the implementation metadata.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":1000,"step":1,"description":"Article protocol default."},
            {"key":"max_distance","label":"Maximum sensory distance","type":"number","default":100.0,"min":0.001,"max":100000,"step":1,"description":"Maximum distance threshold in the source implementation."},
        ],
    },
    "TS": {
        "name": "Transit Search (TS)", "family": "physics", "role": "PySOA paper comparator",
        "description": "Five-phase exoplanet-inspired search: galaxy, transit, planet, neighbor and exploitation.",
        "equation": "Galaxy: LR=LGalaxy+D−Noise; transit compares luminosity; planet/neighbor phases average SN candidates; exploitation refines the elite.",
        "update_rule": "Select ns promising galaxy regions, detect transit events from luminosity changes, then search planet or neighbor zones and refine the best solution.",
        "pseudocode": ["Initialize galaxy center and ns×SN habitable regions.", "Evaluate regions and select ns main stars.", "For each star, estimate old/new luminosity and detect transit.", "Search planet candidates if transit is detected; otherwise search neighbor candidates.", "Apply local exploitation and update the best solution until NFE is exhausted."],
        "complexity": "O(ns×SN×D) per major cycle, excluding objective cost.",
        "scientific_note": "Paper-derived implementation based on Mirrashid & Naderpour (2022), DOI 10.1016/j.rico.2022.100127. PySOA Table 4 settings ns=3, SN=10, G=0.1 are exposed. Author Python and MATLAB sources are identified; numerical parity is pending.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":3,"max":1000,"step":1,"description":"Number of initial galaxy regions."},
            {"key":"main_stars","label":"Main stars (ns)","type":"integer","default":3,"min":1,"max":100,"step":1,"description":"PySOA Table 4 value."},
            {"key":"signal_to_noise","label":"Signal-to-noise (SN)","type":"integer","default":10,"min":1,"max":100,"step":1,"description":"PySOA Table 4 value."},
            {"key":"gravitational_constant","label":"Gravitational constant (G)","type":"number","default":0.1,"min":0.0001,"max":10,"step":0.01,"description":"PySOA Table 4 value; the current basic TS paper port does not yet use the later Roche-limit TS variant."},
        ],
    },
    "COVIDOA": {
        "name": "Coronavirus Disease Optimization Algorithm (COVIDOA)", "family": "evolutionary", "role": "PySOA paper comparator",
        "description": "Single-objective evolutionary optimizer inspired by coronavirus replication, frameshifting, protein recombination and mutation.",
        "equation": "S_k(1:Shn)=U(lb,ub); S_k(Shn+1:D)=P(1:D−Shn); mutation replaces genes with probability MR.",
        "update_rule": "Generate Np shifted proteins from each parent, recombine them coordinate-wise, mutate with MR, and greedily replace the parent if improved.",
        "pseudocode": ["Initialize and evaluate population.", "For each parent, generate Np proteins using +Shn frameshifting.", "Recombine proteins to form a new virion.", "Mutate each coordinate with probability MR.", "Evaluate and replace the parent if improved; repeat to the NFE budget."],
        "complexity": "O(N×Np×D) per generation, excluding objective cost.",
        "scientific_note": "Paper-derived implementation based on Khalid et al. (2022), DOI 10.1007/s00521-022-07639-x. Parameters MR=0.1, Np=2, Shn=1 follow PySOA Table 4. Protein crossover details must be checked against the author MATLAB code; parity pending.",
        "parameters": [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":1000,"step":1,"description":"Number of virus particles."},
            {"key":"mutation_rate","label":"Mutation rate (MR)","type":"number","default":0.1,"min":0,"max":1,"step":0.01,"description":"PySOA Table 4 value."},
            {"key":"number_of_proteins","label":"Number of proteins (Np)","type":"integer","default":2,"min":2,"max":100,"step":1,"description":"PySOA Table 4 value."},
            {"key":"shifting_number","label":"Shifting number (Shn)","type":"integer","default":1,"min":1,"max":100,"step":1,"description":"PySOA Table 4 value."},
        ],
    },
    "xSCMA-ES": {
        "name": "Exponential Simplified CMA-ES (xSCMA-ES)", "family": "evolutionary", "role": "PySOA paper comparator",
        "description": "CMA-ES variant using direct multiplicative mutation-matrix adaptation with a first-order exponential approximation and Heaviside gating.",
        "equation": "xᵢ ~ m + σMzᵢ; M update uses first-order multiplicative adaptation; Heaviside gate controls evolution-path adaptation.",
        "update_rule": "Rank sampled Gaussian candidates, recombine the μ best, update evolution paths and step size, and adapt M multiplicatively rather than decomposing C.",
        "pseudocode": ["Initialize mean, step size, mutation matrix M=I and evolution paths.", "Sample λ Gaussian candidates using m+σMz.", "Rank candidates and recombine the μ best.", "Update evolution paths and apply Heaviside gating.", "Apply first-order multiplicative M-matrix update and step-size adaptation."],
        "complexity": "O(D²) matrix operations per generation in this dense implementation, excluding objective cost.",
        "scientific_note": "The PySOA reference [9] is Karmakar et al. (2023), DOI 10.1016/j.swevo.2023.101296. Publisher abstract confirms first-order exponential M-matrix adaptation and Heaviside gating. Full equations were not accessible during this build; the current class is provisional and must not be treated as author-equivalent.",
        "parameters": [
            {"key":"population_size","label":"Population size (λ)","type":"integer","default":30,"min":4,"max":1000,"step":1,"description":"PySOA protocol population size."},
            {"key":"parents","label":"Number of parents (μ)","type":"integer","default":15,"min":1,"max":999,"step":1,"description":"Table 4 says population-dependent; μ=floor(λ/2) is the explicit provisional assumption."},
            {"key":"initial_sigma_fraction","label":"Initial σ fraction","type":"number","default":0.3,"min":0.001,"max":1,"step":0.01,"description":"Provisional bound-scaled initialization; exact formula not specified in PySOA Table 4."},
        ],
    },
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
