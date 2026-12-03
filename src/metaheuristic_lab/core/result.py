from dataclasses import dataclass

@dataclass
class OptimizationResult:
    best_position: object
    best_fitness: float
    nfe: int
    runtime_seconds: float
    convergence: list
    seed: int
    algorithm: str
    problem: str
