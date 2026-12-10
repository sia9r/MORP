# Built-in Algorithm Catalog — MORP 1.1.0

MORP 1.1.0 registers 16 first-party continuous, bounded, single-objective minimizers. The eight additions in v1.1.0 are implemented in `metaheuristic_lab/algorithms/expanded.py`; they do not bundle or copy implementation code from third-party packages.

| ID | Method | Main mechanism | Primary reference |
|---|---|---|---|
| RandomSearch | Random Search | Uniform sampling baseline | General baseline |
| PSO | Particle Swarm Optimization | Global-best particle update | Kennedy & Eberhart (1995), DOI 10.1109/ICNN.1995.488968 |
| DE | Differential Evolution | DE/rand/1/bin | Storn & Price (1997), DOI 10.1023/A:1008202821328 |
| GWO | Grey Wolf Optimizer | Alpha/beta/delta leadership | Mirjalili et al. (2014), DOI 10.1016/j.advengsoft.2013.12.007 |
| WOA | Whale Optimization Algorithm | Encircling, random search, spiral | Mirjalili & Lewis (2016), DOI 10.1016/j.advengsoft.2016.01.008 |
| ABC | Artificial Bee Colony | Employed/onlooker/scout | Karaboga & Basturk (2007), DOI 10.1007/s10898-007-9149-x |
| GA | Real-coded Genetic Algorithm | Tournament, BLX-alpha, Gaussian mutation | Holland (1992); Goldberg (1989) |
| SA | Simulated Annealing | Gaussian proposals, geometric cooling | Kirkpatrick et al. (1983), DOI 10.1126/science.220.4598.671 |
| FA | Firefly Algorithm | Distance-decaying attraction | Yang (2009), DOI 10.1007/978-3-642-04944-6_14 |
| BA | Bat Algorithm | Frequency/velocity/loudness/pulse rate | Yang (2010), NICSO 2010 |
| SCA | Sine Cosine Algorithm | Sine/cosine position updates | Mirjalili (2016), DOI 10.1016/j.knosys.2015.12.022 |
| HS | Harmony Search | Memory consideration and pitch adjustment | Mahdavi et al. (2007), DOI 10.1016/j.amc.2006.11.033 |
| CS | Cuckoo Search | Lévy-flight proposals and abandonment | Yang & Deb (2009), NaBIC 2009 |
| MFO | Moth-Flame Optimizer | Spiral trajectories around flames | Mirjalili (2015), DOI 10.1016/j.knosys.2015.07.006 |
| SSA | Salp Swarm Algorithm | Leader/follower chain | Mirjalili et al. (2017), DOI 10.1016/j.advengsoft.2017.07.002 |
| ALO | Ant Lion Optimizer | Ant walks guided by antlions and elite | Mirjalili (2015), DOI 10.1016/j.advengsoft.2015.01.010 |

## Interpretation and caveats

- The name of a published algorithm may cover multiple variants. MORP documents the concrete update rules and parameters exposed by its implementation.
- These algorithms are stochastic heuristics. A finite benchmark test does not establish global convergence or universal superiority.
- The implementations use MORP's objective-evaluation budget and bounded-domain contract. Method-specific simplifications and boundary handling should be reported.
- Algorithmic novelty should be based on a defensible mechanism and controlled evidence, not a new metaphor alone. See Camacho Villalón et al. (2023), [critical analysis manuscript](https://iridia.ulb.ac.be/~ccamacho/publications/ITOR-Exposing.pdf).
