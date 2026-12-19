import numpy as np
import pytest

from metaheuristic_lab.algorithms.reference_baselines_batch02 import (
    HippopotamusOptimization,
    MantisSearchAlgorithm,
    PelicanOptimizationAlgorithm,
    GyroFireworksAlgorithm,
    KirchhoffsLawAlgorithm,
)
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.core.problem import ContinuousProblem


@pytest.mark.parametrize("factory", [
    HippopotamusOptimization,
    MantisSearchAlgorithm,
    PelicanOptimizationAlgorithm,
    GyroFireworksAlgorithm,
    KirchhoffsLawAlgorithm,
])
def test_batch02_reference_algorithms_respect_exact_nfe_and_bounds(factory):
    problem = ContinuousProblem(
        name="Sphere", dimension=5, lower_bound=-5.0, upper_bound=5.0,
        objective=lambda x: float(np.sum(x * x)), optimum=0.0,
    )
    result = factory(population_size=10).optimize(problem, seed=29, max_evals=137)
    assert result.nfe == 137
    assert np.isfinite(result.best_fitness)
    assert result.best_position.shape == (5,)
    assert np.all(result.best_position >= -5.0)
    assert np.all(result.best_position <= 5.0)
    assert result.convergence[-1]["nfe"] == 137
    assert result.metadata["validation_status"]


def test_batch02_algorithms_are_registered_and_catalogued():
    registry = get_algorithm_registry(discover_plugins=False)
    for name in ("HO", "MSA", "POA", "GFA", "KLA"):
        assert name in registry.names()
        assert registry.info(name).scientific_note
        instance = registry.create(name)
        assert instance.name == name
