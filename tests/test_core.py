import numpy as np
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.algorithms.random_search import RandomSearch

def test_known_optima():
    reg=get_benchmark_registry(10); z=np.zeros(10)
    for n in ("Sphere","Rastrigin","Ackley","Griewank"): assert abs(reg[n].evaluate(z))<1e-8
    assert abs(reg["Rosenbrock"].evaluate(np.ones(10)))<1e-8

def test_random_search_reproducible():
    p=get_benchmark_registry(5)["Sphere"]; a=RandomSearch()
    x=a.optimize(p,seed=42,max_evals=100); y=a.optimize(p,seed=42,max_evals=100)
    assert x.best_fitness==y.best_fitness and x.nfe==100
