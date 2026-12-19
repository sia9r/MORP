import numpy as np
from metaheuristic_lab.algorithms.pysoa import PySOA
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.core.problem import ContinuousProblem


def test_pysoa_registered_as_focal_method():
    registry = get_algorithm_registry(discover_plugins=False)
    assert "PySOA" in registry.names()
    assert registry.create("PySOA", population_size=8).name == "PySOA"


def test_pysoa_original_uniform_initializer_contract_and_exact_nfe():
    problem = ContinuousProblem(
        name="Sphere", dimension=5, lower_bound=-5.0, upper_bound=5.0,
        objective=lambda x: float(np.dot(x, x)), optimum=0.0,
    )
    result = PySOA(population_size=10).optimize(problem, seed=13, max_evals=137)
    assert result.nfe == 137
    assert np.isfinite(result.best_fitness)
    assert np.all(result.best_position >= -5.0)
    assert np.all(result.best_position <= 5.0)
    assert result.metadata["initialization"] == "uniform_random (as in initialization.m)"
    assert result.convergence[-1]["nfe"] == 137
