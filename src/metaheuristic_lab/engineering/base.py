from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class EngineeringEvaluation:
    objective: float
    decision_variables: dict
    constraint_values: dict
    total_violation: float
    feasible: bool

class EngineeringProblem(ABC):
    name: str
    reference: str | None = None

    @abstractmethod
    def evaluate(self, decision_variables: dict) -> EngineeringEvaluation:
        raise NotImplementedError
