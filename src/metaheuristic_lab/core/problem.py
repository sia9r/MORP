from dataclasses import dataclass
from typing import Callable
import numpy as np

@dataclass(frozen=True)
class ContinuousProblem:
    name: str
    dimension: int
    lower_bound: float
    upper_bound: float
    objective: Callable
    optimum: float = 0.0
    family: str = "classical"

    def bounds(self):
        if self.lower_bound >= self.upper_bound:
            raise ValueError("Invalid bounds")
        return (np.full(self.dimension, self.lower_bound),
                np.full(self.dimension, self.upper_bound))

    def evaluate(self, x):
        x = np.asarray(x, dtype=float)
        if x.shape != (self.dimension,) or not np.all(np.isfinite(x)):
            raise ValueError(f"Expected a finite vector of shape ({self.dimension},)")
        return float(self.objective(x))
