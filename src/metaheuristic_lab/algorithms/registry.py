# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-0A7A35BBF06C9E6C

from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import Any, Callable, Mapping

from metaheuristic_lab.algorithms.catalog import ALGORITHM_CATALOG
from metaheuristic_lab.plugins.manager import is_plugin_enabled
from metaheuristic_lab.metadata import (
    algorithm_capabilities,
    algorithm_tags,
    validate_parameter_schema,
)

from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
from metaheuristic_lab.algorithms.reference_baselines import (
    HolisticSwarmOptimization, BirdsOfPreyBasedOptimization,
    DwarfMongooseOptimizationAlgorithm, SnakeOptimizer,
)
from metaheuristic_lab.algorithms.reference_baselines_batch02 import (
    HippopotamusOptimization, MantisSearchAlgorithm, PelicanOptimizationAlgorithm,
    GyroFireworksAlgorithm, KirchhoffsLawAlgorithm,
)
from metaheuristic_lab.algorithms.reference_baselines_batch03 import (
    TransitSearch, CoronavirusDiseaseOptimizationAlgorithm, ExponentialSimplifiedCMAES,
)
from metaheuristic_lab.algorithms.pysoa import PySOA
from metaheuristic_lab.algorithms.artificial_bee_colony import ArtificialBeeColony
from metaheuristic_lab.algorithms.differential_evolution import DifferentialEvolution
from metaheuristic_lab.algorithms.genetic_algorithm import RealCodedGeneticAlgorithm
from metaheuristic_lab.algorithms.grey_wolf import GreyWolfOptimizer
from metaheuristic_lab.algorithms.particle_swarm import ParticleSwarmOptimization
from metaheuristic_lab.algorithms.random_search import RandomSearch
from metaheuristic_lab.algorithms.simulated_annealing import SimulatedAnnealing
from metaheuristic_lab.algorithms.whale_optimization import WhaleOptimizationAlgorithm
from metaheuristic_lab.algorithms.expanded import (
    FireflyAlgorithm, BatAlgorithm, SineCosineAlgorithm, HarmonySearch,
    CuckooSearch, MothFlameOptimizer, SalpSwarmAlgorithm, AntLionOptimizer,
)


@dataclass(frozen=True)
class AlgorithmInfo:
    name: str
    family: str
    description: str
    role: str
    display_name: str
    equation: str = "See plugin documentation."
    update_rule: str = "Provided by the registered implementation."
    pseudocode: tuple[str, ...] = ()
    complexity: str = "Not declared by plugin."
    scientific_note: str = "Third-party plugin; inspect its source and citation before research use."
    parameters: tuple[dict[str, Any], ...] = ()
    source: str = "builtin"
    tags: tuple[str, ...] = ()
    capabilities: dict[str, Any] | None = None


class AlgorithmRegistry:
    """Factory registry; algorithms are created per run to avoid shared state."""

    def __init__(self) -> None:
        self._factories: dict[str, tuple[Callable[..., OptimizationAlgorithm], AlgorithmInfo]] = {}
        self.plugin_diagnostics: list[dict[str, str]] = []

    def register(
        self,
        name: str,
        factory: Callable[..., OptimizationAlgorithm],
        *,
        family: str,
        description: str,
        role: str = "baseline",
        display_name: str | None = None,
        equation: str = "See plugin documentation.",
        update_rule: str = "Provided by the registered implementation.",
        pseudocode: tuple[str, ...] | list[str] = (),
        complexity: str = "Not declared by plugin.",
        scientific_note: str = "Third-party plugin; inspect its source and citation before research use.",
        parameters: tuple[dict[str, Any], ...] | list[dict[str, Any]] = (),
        source: str = "builtin",
        tags: tuple[str, ...] | list[str] = (),
        capabilities: Mapping[str, Any] | None = None,
    ) -> None:
        if not name or name in self._factories:
            raise ValueError(f"algorithm name is empty or already registered: {name!r}")
        if not callable(factory):
            raise TypeError("algorithm factory must be callable")
        if isinstance(tags, str) or not isinstance(tags, (tuple, list)):
            raise TypeError("algorithm tags must be a list or tuple of namespaced strings")
        if any(not isinstance(tag, str) for tag in tags):
            raise TypeError("algorithm tags must contain only strings")
        parameter_schema = validate_parameter_schema(parameters, source=f"algorithm {name}")
        factory_capabilities = algorithm_capabilities(
            factory,
            explicit=capabilities,
            parameter_schema=parameter_schema,
        )
        is_population_based = bool(factory_capabilities["population_based"])
        normalized_tags = tuple(algorithm_tags(
            family=family,
            source=source,
            population_based=is_population_based,
            explicit=tags,
        ))
        info = AlgorithmInfo(
            name=name,
            family=family,
            description=description,
            role=role,
            display_name=display_name or name,
            equation=equation,
            update_rule=update_rule,
            pseudocode=tuple(pseudocode),
            complexity=complexity,
            scientific_note=scientific_note,
            parameters=parameter_schema,
            source=source,
            tags=normalized_tags,
            capabilities=factory_capabilities,
        )
        self._factories[name] = (factory, info)

    def create(self, name: str, **kwargs: Any) -> OptimizationAlgorithm:
        try:
            factory, _ = self._factories[name]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc
        instance = factory(**kwargs)
        if not isinstance(instance, OptimizationAlgorithm):
            raise TypeError(
                f"algorithm factory {name!r} returned {type(instance).__name__}; "
                "expected an OptimizationAlgorithm"
            )
        return instance

    def factory(self, name: str) -> Callable[..., OptimizationAlgorithm]:
        try:
            return self._factories[name][0]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc

    def info(self, name: str) -> AlgorithmInfo:
        try:
            return self._factories[name][1]
        except KeyError as exc:
            raise KeyError(f"Unknown algorithm: {name}") from exc

    def list(self) -> list[AlgorithmInfo]:
        return [info for _, info in self._factories.values()]

    def names(self) -> list[str]:
        return list(self._factories)

    def records(self) -> list[dict[str, Any]]:
        return [
            {
                "id": info.name,
                "name": info.name,
                "display_name": info.display_name,
                "base_algorithm": info.name,
                "family": info.family,
                "role": info.role,
                "description": info.description,
                "equation": info.equation,
                "update_rule": info.update_rule,
                "pseudocode": list(info.pseudocode),
                "complexity": info.complexity,
                "scientific_note": info.scientific_note,
                "parameters": [
                    dict(item, value=item.get("default"))
                    for item in info.parameters
                ],
                "parameter_schema": [dict(item) for item in info.parameters],
                "tags": list(info.tags),
                "capabilities": dict(info.capabilities or {}),
                "is_custom": False,
                "source": info.source,
            }
            for info in self.list()
        ]

    def _load_entry_point_plugins(self) -> None:
        try:
            candidates = entry_points(group="morp.algorithms")
        except TypeError:  # Python 3.10 compatibility
            candidates = entry_points().get("morp.algorithms", [])

        for point in sorted(candidates, key=lambda item: item.name.casefold()):
            if not is_plugin_enabled("algorithms", point.name):
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "disabled",
                    "message": "Plugin is disabled by the local MORP plugin policy.",
                })
                continue
            try:
                factory = point.load()
                if not callable(factory):
                    raise TypeError("entry point must resolve to a callable factory/class")
                metadata = getattr(factory, "morp_metadata", {})
                if not isinstance(metadata, dict):
                    metadata = {}
                self.register(
                    point.name,
                    factory,
                    family=str(metadata.get("family", getattr(factory, "family", "plugin"))),
                    description=str(metadata.get(
                        "description", getattr(factory, "description", "Third-party MORP algorithm plugin.")
                    )),
                    role=str(metadata.get("role", "third-party plugin")),
                    display_name=str(metadata.get("display_name", getattr(factory, "name", point.name))),
                    equation=str(metadata.get("equation", "See plugin documentation.")),
                    update_rule=str(metadata.get("update_rule", "Provided by the registered implementation.")),
                    pseudocode=metadata.get("pseudocode", ()),
                    complexity=str(metadata.get("complexity", "Not declared by plugin.")),
                    scientific_note=str(metadata.get(
                        "scientific_note",
                        "Third-party plugin; inspect its source, validation and citation before research use.",
                    )),
                    parameters=metadata.get("parameters", metadata.get("parameter_schema", ())),
                    source=f"entry-point:{point.group}",
                    tags=metadata.get("tags", ()),
                    capabilities=metadata.get("capabilities", {}),
                )
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "loaded",
                    "message": "Algorithm entry point registered.",
                })
            except Exception as exc:
                self.plugin_diagnostics.append({
                    "plugin": point.name,
                    "kind": "algorithm",
                    "status": "error",
                    "message": f"{type(exc).__name__}: {exc}",
                })


def get_algorithm_registry(*, discover_plugins: bool = True) -> AlgorithmRegistry:
    registry = AlgorithmRegistry()
    registry.register(
        "RandomSearch", RandomSearch, family="baseline",
        description=RandomSearch.description, role="smoke-test/baseline",
        parameters=ALGORITHM_CATALOG["RandomSearch"]["parameters"],
    )
    registry.register(
        "PSO", ParticleSwarmOptimization, family="swarm",
        description=ParticleSwarmOptimization.description,
        parameters=ALGORITHM_CATALOG["PSO"]["parameters"],
    )
    registry.register(
        "DE", DifferentialEvolution, family="evolutionary",
        description=DifferentialEvolution.description,
        parameters=ALGORITHM_CATALOG["DE"]["parameters"],
    )
    registry.register(
        "GWO", GreyWolfOptimizer, family="swarm",
        description=GreyWolfOptimizer.description,
        parameters=ALGORITHM_CATALOG["GWO"]["parameters"],
    )
    registry.register(
        "WOA", WhaleOptimizationAlgorithm, family="swarm",
        description=WhaleOptimizationAlgorithm.description,
        parameters=ALGORITHM_CATALOG["WOA"]["parameters"],
    )
    registry.register(
        "ABC", ArtificialBeeColony, family="swarm",
        description=ArtificialBeeColony.description,
        parameters=ALGORITHM_CATALOG["ABC"]["parameters"],
    )
    registry.register(
        "GA", RealCodedGeneticAlgorithm, family="evolutionary",
        description=RealCodedGeneticAlgorithm.description,
        parameters=ALGORITHM_CATALOG["GA"]["parameters"],
    )
    registry.register(
        "SA", SimulatedAnnealing, family="trajectory",
        description=SimulatedAnnealing.description,
        parameters=ALGORITHM_CATALOG["SA"]["parameters"],
    )
    # Research comparison candidates. Scientific notes deliberately retain
    # source/parity caveats until author MATLAB parity tests are completed.
    for name, factory, family in (
        ("HSO", HolisticSwarmOptimization, "swarm"),
        ("BPBO", BirdsOfPreyBasedOptimization, "swarm"),
        ("DMOA", DwarfMongooseOptimizationAlgorithm, "swarm"),
        ("SO", SnakeOptimizer, "swarm"),
    ):
        record = ALGORITHM_CATALOG[name]
        registry.register(
            name, factory, family=family,
            description=record["description"],
            equation=record["equation"],
            update_rule=record["update_rule"],
            pseudocode=record["pseudocode"],
            complexity=record["complexity"],
            scientific_note=record["scientific_note"],
            parameters=record["parameters"],
            source="builtin",
            tags=["research:pysoa-comparator", "validation:parity-pending"],
        )
    # Batch 02 research comparators; parity status is explicit in the catalog.
    for name, factory, family in (
        ("HO", HippopotamusOptimization, "swarm"),
        ("MSA", MantisSearchAlgorithm, "swarm"),
        ("POA", PelicanOptimizationAlgorithm, "swarm"),
        ("GFA", GyroFireworksAlgorithm, "physics"),
        ("KLA", KirchhoffsLawAlgorithm, "physics"),
    ):
        record = ALGORITHM_CATALOG[name]
        registry.register(
            name, factory, family=family,
            description=record["description"], equation=record["equation"],
            update_rule=record["update_rule"], pseudocode=record["pseudocode"],
            complexity=record["complexity"], scientific_note=record["scientific_note"],
            parameters=record["parameters"], source="builtin",
            tags=["research:pysoa-comparator", "validation:parity-pending"],
        )
    # PySOA itself is the focal algorithm in the user's reproduction study.
    record = ALGORITHM_CATALOG["PySOA"]
    registry.register(
        "PySOA", PySOA, family="bio-inspired", description=record["description"],
        equation=record["equation"], update_rule=record["update_rule"],
        pseudocode=record["pseudocode"], complexity=record["complexity"],
        scientific_note=record["scientific_note"], parameters=record["parameters"],
        source="builtin", tags=["research:pysoa-focal", "validation:source-port-rng-differs"],
    )
    # Final three PySOA paper comparator candidates; source/parity caveats remain explicit.
    for name, factory, family in (
        ("TS", TransitSearch, "physics"),
        ("COVIDOA", CoronavirusDiseaseOptimizationAlgorithm, "evolutionary"),
        ("xSCMA-ES", ExponentialSimplifiedCMAES, "evolutionary"),
    ):
        record = ALGORITHM_CATALOG[name]
        registry.register(
            name, factory, family=family, description=record["description"],
            equation=record["equation"], update_rule=record["update_rule"],
            pseudocode=record["pseudocode"], complexity=record["complexity"],
            scientific_note=record["scientific_note"], parameters=record["parameters"],
            source="builtin", tags=["research:pysoa-comparator", "validation:parity-pending"],
        )
    # Additional first-party implementations. Equations and bibliographic sources
    # are recorded in the catalog; implementations are original MORP code.
    expanded = [
        ("FA", FireflyAlgorithm, "Firefly Algorithm (FA)", "swarm", "Yang (2009), Firefly algorithm, DOI:10.1007/978-3-642-04944-6_14", [
            {"key":"population_size","label":"Population size","type":"integer","default":25,"min":2,"max":500,"step":1,"description":"Number of fireflies."},
            {"key":"alpha","label":"Randomization scale","type":"number","default":0.25,"min":0,"max":2,"step":0.05,"description":"Random movement scale."},
            {"key":"beta0","label":"Base attractiveness","type":"number","default":1.0,"min":0,"max":5,"step":0.1,"description":"Attractiveness at zero distance."},
            {"key":"gamma_","label":"Light absorption","type":"number","default":1.0,"min":0,"max":10,"step":0.1,"description":"Distance decay coefficient."},
        ]),
        ("BA", BatAlgorithm, "Bat Algorithm (BA)", "swarm", "Yang (2010), A new metaheuristic bat-inspired algorithm, NICSO 2010", [
            {"key":"population_size","label":"Population size","type":"integer","default":25,"min":2,"max":500,"step":1,"description":"Number of bats."},
            {"key":"frequency_min","label":"Minimum frequency","type":"number","default":0.0,"min":0,"max":10,"step":0.1,"description":"Minimum frequency."},
            {"key":"frequency_max","label":"Maximum frequency","type":"number","default":2.0,"min":0.01,"max":20,"step":0.1,"description":"Maximum frequency."},
            {"key":"loudness","label":"Initial loudness","type":"number","default":0.9,"min":0.01,"max":1,"step":0.01,"description":"Initial loudness."},
            {"key":"pulse_rate","label":"Pulse rate","type":"number","default":0.5,"min":0,"max":1,"step":0.01,"description":"Initial pulse rate."},
        ]),
        ("SCA", SineCosineAlgorithm, "Sine Cosine Algorithm (SCA)", "mathematics-based", "Mirjalili (2016), SCA: A Sine Cosine Algorithm, DOI:10.1016/j.knosys.2015.12.022", [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":500,"step":1,"description":"Number of search agents."},
            {"key":"a","label":"Control parameter","type":"number","default":2.0,"min":0.01,"max":10,"step":0.1,"description":"Initial amplitude of the control parameter."},
        ]),
        ("HS", HarmonySearch, "Harmony Search (HS)", "music-inspired", "Mahdavi et al. (2007), An improved harmony search algorithm, DOI:10.1016/j.amc.2006.11.033", [
            {"key":"population_size","label":"Harmony memory size","type":"integer","default":30,"min":2,"max":500,"step":1,"description":"Number of stored harmonies."},
            {"key":"harmony_memory_rate","label":"Harmony memory rate","type":"number","default":0.95,"min":0,"max":1,"step":0.01,"description":"Probability of memory consideration."},
            {"key":"pitch_adjustment_rate","label":"Pitch adjustment rate","type":"number","default":0.3,"min":0,"max":1,"step":0.01,"description":"Probability of pitch adjustment."},
            {"key":"bandwidth","label":"Bandwidth","type":"number","default":0.01,"min":0,"max":1,"step":0.001,"description":"Pitch adjustment scale as a fraction of range."},
        ]),
        ("CS", CuckooSearch, "Cuckoo Search (CS)", "swarm", "Yang & Deb (2009), Cuckoo Search via Levy flights, NaBIC 2009", [
            {"key":"population_size","label":"Nest count","type":"integer","default":25,"min":2,"max":500,"step":1,"description":"Number of nests."},
            {"key":"abandonment_probability","label":"Abandonment probability","type":"number","default":0.25,"min":0,"max":1,"step":0.01,"description":"Fractional probability of nest replacement."},
            {"key":"levy_beta","label":"Levy exponent","type":"number","default":1.5,"min":1.01,"max":1.99,"step":0.01,"description":"Stable Levy-flight exponent."},
        ]),
        ("MFO", MothFlameOptimizer, "Moth-Flame Optimizer (MFO)", "swarm", "Mirjalili (2015), Moth-flame optimization, DOI:10.1016/j.knosys.2015.07.006", [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":500,"step":1,"description":"Number of moths."},
            {"key":"spiral_constant","label":"Spiral constant","type":"number","default":1.0,"min":0.01,"max":10,"step":0.1,"description":"Logarithmic spiral shape constant."},
        ]),
        ("SSA", SalpSwarmAlgorithm, "Salp Swarm Algorithm (SSA)", "swarm", "Mirjalili et al. (2017), Salp Swarm Algorithm, DOI:10.1016/j.advengsoft.2017.07.002", [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":500,"step":1,"description":"Number of salps."},
        ]),
        ("ALO", AntLionOptimizer, "Ant Lion Optimizer (ALO)", "swarm", "Mirjalili (2015), The ant lion optimizer, DOI:10.1016/j.advengsoft.2015.01.010", [
            {"key":"population_size","label":"Population size","type":"integer","default":30,"min":2,"max":500,"step":1,"description":"Number of ants and antlions."},
        ]),
    ]
    method_details = {
        "FA": ("xᵢ ← xᵢ + β₀ exp(−γrᵢⱼ²)(xⱼ−xᵢ) + αε", "Less bright fireflies move toward brighter fireflies; attractiveness decays with squared normalized distance.", ["Initialize and evaluate fireflies.", "For each less-fit firefly, visit brighter fireflies.", "Move toward each brighter firefly with distance-decaying attraction and randomization.", "Repair bounds, evaluate candidates and retain improvements.", "Return the best-so-far firefly." ]),
        "BA": ("fᵢ ∈ [fmin,fmax]; vᵢ ← vᵢ +(xᵢ−x*)fᵢ; xᵢ ← xᵢ+vᵢ", "Update frequency and velocity; use local random walks according to pulse rate, and accept improvements according to loudness.", ["Initialize bats, velocities, loudness and pulse rates.", "Sample a frequency and update velocity and position.", "With low pulse probability, generate a local walk around the best bat.", "Accept improved solutions using loudness; adapt loudness and pulse rate.", "Return the best bat." ]),
        "SCA": ("Xᵢ(t+1)=Xᵢ(t)+r₁·sin/cos(r₂)·|r₃Pᵢ−Xᵢ(t)|", "A control amplitude decreases linearly; random sine/cosine updates move agents relative to the incumbent.", ["Initialize and evaluate search agents.", "Decrease the control amplitude with evaluation progress.", "Update each coordinate with a sine or cosine displacement around the best position.", "Repair bounds and evaluate the new position.", "Return the best-so-far agent." ]),
        "HS": ("x_newⱼ ∈ HMⱼ with HMCR; pitch adjust with PAR; otherwise random", "Construct a new harmony coordinate-wise from memory consideration, pitch adjustment or random selection; replace the worst harmony if improved.", ["Initialize harmony memory.", "Construct a new harmony coordinate by coordinate.", "Apply pitch adjustment to selected memory coordinates.", "Evaluate the harmony and replace the worst memory member if better.", "Return the best harmony." ]),
        "CS": ("x_new = xᵢ + λ·Levy(β)·(upper−lower)", "Generate Lévy-flight nest proposals, perform greedy replacement, and probabilistically abandon a subset of nests.", ["Initialize nests and evaluate them.", "Choose a nest and generate a Lévy-flight proposal.", "Compare against a randomly selected nest and keep the better solution.", "Abandon a probabilistic subset and reinitialize those nests.", "Return the best nest." ]),
        "MFO": ("Mᵢ = Dᵢ·eᵇᵗ·cos(2πt)+Fⱼ", "Moths move on logarithmic spirals around ranked flames; the number of active flames decreases over time.", ["Initialize moths and rank flame positions.", "Decrease the active flame count as the budget is consumed.", "Move each moth on a logarithmic spiral around its assigned flame.", "Evaluate and update the best-so-far solution and ranked flames.", "Return the best flame." ]),
        "SSA": ("X₁ⱼ ← Fⱼ ± c₁((ubⱼ−lbⱼ)c₂+lbⱼ); Xᵢ ← (Xᵢ+Xᵢ₋₁)/2", "The leader explores around the food source with a decaying coefficient; followers update by averaging with the preceding salp.", ["Initialize and evaluate the salp chain.", "Update the leader around the current food source using a decaying coefficient.", "Update each follower from the midpoint of its position and predecessor.", "Repair bounds, evaluate positions and update the food source.", "Return the best food-source position." ]),
        "ALO": ("Ant position = mean(random walk around selected antlion, random walk around elite)", "Select an antlion using rank-based roulette and guide ant random walks around the selected antlion and current elite.", ["Initialize ants and antlions and evaluate them.", "Select an antlion using rank-based selection.", "Generate random-walk candidates around the selected antlion and elite.", "Evaluate ants and replace weaker antlions when improved.", "Return the best antlion/elite position." ]),
    }
    for key, factory, display_name, family, citation, parameters in expanded:
        equation, update_rule, pseudocode = method_details[key]
        registry.register(
            key, factory, family=family, description=factory.description,
            display_name=display_name, parameters=parameters,
            equation=equation, update_rule=update_rule, pseudocode=pseudocode,
            complexity="O(ND) update/storage per population cycle, excluding objective evaluation; implementation-specific loops may add method-dependent factors.",
            scientific_note=(f"MORP first-party implementation based on the published method. Reference: {citation}. "
                            "This is the specific variant described by the update rule above; verify settings and report the variant when publishing results."),
        )
    if discover_plugins:
        registry._load_entry_point_plugins()
    return registry
