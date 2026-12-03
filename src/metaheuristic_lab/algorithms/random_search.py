from time import perf_counter
import numpy as np
from metaheuristic_lab.core.result import OptimizationResult
from metaheuristic_lab.algorithms.base import OptimizationAlgorithm

class RandomSearch(OptimizationAlgorithm):
    """Pipeline smoke-test only; not a competitive scientific baseline."""
    name = "RandomSearch"

    def optimize(self, problem, *, seed: int, max_evals: int):
        if max_evals < 1:
            raise ValueError("max_evals must be >= 1")
        rng = np.random.default_rng(seed)
        lo, hi = problem.bounds()
        best_x, best_f = None, float("inf")
        trace = []
        start = perf_counter()
        for i in range(1, max_evals + 1):
            x = rng.uniform(lo, hi)
            f = problem.evaluate(x)
            if f < best_f:
                best_x, best_f = x.copy(), f
            if i == 1 or i % max(1, max_evals // 100) == 0 or i == max_evals:
                trace.append({"nfe": i, "best_so_far": float(best_f)})
        return OptimizationResult(best_x, float(best_f), max_evals,
            perf_counter()-start, trace, seed, self.name, problem.name)
