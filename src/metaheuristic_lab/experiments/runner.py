from metaheuristic_lab.core.problem import ContinuousProblem


def run_single(algorithm, problem: ContinuousProblem, *, seed: int, max_evals: int,
               progress_callback=None):
    """Run one algorithm/problem pair through the common optimizer contract."""
    return algorithm.optimize(
        problem, seed=seed, max_evals=max_evals,
        progress_callback=progress_callback,
    )
