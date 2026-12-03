from abc import ABC, abstractmethod

class OptimizationAlgorithm(ABC):
    name = "abstract"

    @abstractmethod
    def optimize(self, problem, *, seed: int, max_evals: int):
        raise NotImplementedError
