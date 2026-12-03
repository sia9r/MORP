import numpy as np
from metaheuristic_lab.core.problem import ContinuousProblem

def sphere(x): return np.sum(x*x)
def rosenbrock(x): return np.sum(100*(x[1:]-x[:-1]**2)**2+(x[:-1]-1)**2)
def rastrigin(x): return 10*x.size+np.sum(x*x-10*np.cos(2*np.pi*x))
def ackley(x):
    return -20*np.exp(-0.2*np.sqrt(np.mean(x*x)))-np.exp(np.mean(np.cos(2*np.pi*x)))+20+np.e
def griewank(x):
    return np.sum(x*x)/4000-np.prod(np.cos(x/np.sqrt(np.arange(1,x.size+1))))+1

def classical_benchmarks(dimension=30):
    if dimension < 2: raise ValueError("dimension must be >= 2")
    specs = [
        ("Sphere",-100,100,sphere),("Rosenbrock",-30,30,rosenbrock),
        ("Rastrigin",-5.12,5.12,rastrigin),("Ackley",-32.768,32.768,ackley),
        ("Griewank",-600,600,griewank)]
    return {n:ContinuousProblem(n,dimension,lo,hi,fn) for n,lo,hi,fn in specs}
