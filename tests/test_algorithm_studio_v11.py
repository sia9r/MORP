from __future__ import annotations

from fastapi.testclient import TestClient
import numpy as np

from metaheuristic_lab.algorithm_studio import AlgorithmProjectStore, convert_matlab_subset
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.core.problem import ContinuousProblem
from metaheuristic_lab.api import app


def test_expanded_algorithms_are_registered_and_budget_exact():
    registry = get_algorithm_registry(discover_plugins=False)
    problem = ContinuousProblem("Sphere", 4, -5, 5, lambda x: float(np.dot(x, x)))
    for key in ("FA", "BA", "SCA", "HS", "CS", "MFO", "SSA", "ALO"):
        optimizer = registry.create(key, population_size=6)
        first = optimizer.optimize(problem, seed=19, max_evals=37)
        second = registry.create(key, population_size=6).optimize(problem, seed=19, max_evals=37)
        assert first.nfe == 37
        assert first.algorithm == key
        assert np.isfinite(first.best_fitness)
        assert first.best_fitness == second.best_fitness
        assert np.array_equal(first.best_position, second.best_position)


def test_algorithm_project_store_creates_immutable_versions_and_components(tmp_path):
    store = AlgorithmProjectStore(tmp_path)
    source = "def optimize(x):\n    return x * x\n"
    project = store.create("My Optimizer", "test project", "PSO", source)
    assert project["current_version"] == "1.0.0"
    saved = store.save_version(project["id"], source + "\n# second version\n", "add note")
    assert saved["current_version"] == "1.0.1"
    assert store.source(project["id"], "1.0.0") == source
    components = {"initialization": "sobol", "mutation": "gaussian"}
    assert store.set_components(project["id"], components)["components"] == components


def test_matlab_subset_conversion_marks_equivalence_unverified_and_returns_function():
    result = convert_matlab_subset("function y = sphere(x)\ny = sum(x.^2);\nend")
    assert result["status"] == "converted"
    assert result["equivalence_status"] == "not_verified"
    assert "return y" in result["python_code"]
    compile(result["python_code"], "converted.py", "exec")


def test_algorithm_studio_api_create_and_matlab_convert(tmp_path, monkeypatch):
    import metaheuristic_lab.api as api_module
    monkeypatch.setattr(api_module, "algorithm_project_store", AlgorithmProjectStore(tmp_path))
    client = TestClient(app)
    created = client.post("/api/v1/algorithm-studio/projects", json={
        "name": "API project", "source_code": "def f(x):\n    return x\n"
    })
    assert created.status_code == 201
    converted = client.post("/api/v1/converters/matlab-to-python", json={
        "source_code": "function y = sphere(x)\ny = sum(x.^2);\nend"
    })
    assert converted.status_code == 200
    assert "return y" in converted.json()["python_code"]


def test_component_operator_library_supports_named_initializers_and_repairs():
    from metaheuristic_lab.operators import initialize, mutate, repair, select_index
    rng = np.random.default_rng(42)
    lower, upper = np.full(5, -2.0), np.full(5, 3.0)
    for method in ("uniform_random", "latin_hypercube", "sobol", "halton", "opposition_based", "chaotic_logistic", "good_point_set", "orthogonal"):
        population = initialize(method, 8, lower, upper, rng)
        assert population.shape[1] == 5
        assert np.all(np.isfinite(population))
        assert np.all(population >= lower - 1e-8)
        assert np.all(population <= upper + 1e-8)
    fitness = np.array([3.0, 1.0, 2.0, 4.0])
    assert select_index("elitist", fitness, rng) == 1
    candidate = mutate("gaussian", np.zeros(5), lower, upper, rng)
    assert repair("reflect", candidate * 100, lower, upper, rng).shape == (5,)


def test_generated_composed_algorithm_is_syntax_valid_and_uses_selected_operators():
    from metaheuristic_lab.algorithm_studio import generate_composed_algorithm, validate_algorithm_source
    source = generate_composed_algorithm({"initialization":"sobol", "selection":"tournament", "mutation":"polynomial", "boundary_handling":"reflect"})
    compile(source, "generated.py", "exec")
    result = validate_algorithm_source(source)
    assert result["contract_status"] == "candidate_found"
    assert "initialize(\"sobol\"" in source
    assert "mutate(\"polynomial\"" in source
    namespace = {}
    exec(source, namespace)
    problem = ContinuousProblem("Sphere", 3, -5, 5, lambda x: float(np.dot(x, x)))
    outcome = namespace["ComposedOptimizer"](population_size=6).optimize(problem, seed=7, max_evals=31)
    assert outcome.nfe == 31
    assert np.isfinite(outcome.best_fitness)
