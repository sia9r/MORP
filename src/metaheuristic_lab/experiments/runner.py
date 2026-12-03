def run_single(algorithm, problem, *, seed, max_evals):
    return algorithm.optimize(problem, seed=seed, max_evals=max_evals)
