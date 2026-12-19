import numpy as np
import pytest
from metaheuristic_lab.algorithms.reference_baselines_batch03 import (
    TransitSearch, CoronavirusDiseaseOptimizationAlgorithm, ExponentialSimplifiedCMAES,
)
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.core.problem import ContinuousProblem


@pytest.mark.parametrize('factory', [TransitSearch, CoronavirusDiseaseOptimizationAlgorithm, ExponentialSimplifiedCMAES])
def test_batch03_exact_nfe_bounds_and_repeatability(factory):
    problem = ContinuousProblem('Sphere', 5, -5.0, 5.0, lambda x: float(np.dot(x, x)), 0.0)
    kwargs = {'population_size': 10}
    if factory is TransitSearch: kwargs.update(main_stars=3, signal_to_noise=3)
    if factory is CoronavirusDiseaseOptimizationAlgorithm: kwargs.update(number_of_proteins=2, shifting_number=1)
    if factory is ExponentialSimplifiedCMAES: kwargs.update(parents=5)
    a = factory(**kwargs).optimize(problem, seed=123, max_evals=137)
    b = factory(**kwargs).optimize(problem, seed=123, max_evals=137)
    assert a.nfe == 137
    assert np.isfinite(a.best_fitness)
    assert a.best_position.shape == (5,)
    assert np.all(a.best_position >= -5) and np.all(a.best_position <= 5)
    assert a.best_fitness == pytest.approx(b.best_fitness)
    assert np.array_equal(a.best_position, b.best_position)
    assert a.convergence[-1]['nfe'] == 137
    assert a.metadata['validation_status']


def test_batch03_registered():
    registry = get_algorithm_registry(discover_plugins=False)
    for name in ('TS', 'COVIDOA', 'xSCMA-ES'):
        assert name in registry.names()
        assert registry.info(name).scientific_note
        assert registry.create(name).name == name
