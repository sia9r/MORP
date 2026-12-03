from metaheuristic_lab.benchmarks.classical import classical_benchmarks

def get_benchmark_registry(dimension=30):
    return classical_benchmarks(dimension)
