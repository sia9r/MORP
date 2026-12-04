# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-D9A31A586CC517D4

from __future__ import annotations

import numpy as np

from metaheuristic_lab.core.problem import ContinuousProblem


def sphere(x: np.ndarray) -> float:
    return float(np.sum(x * x))


def rosenbrock(x: np.ndarray) -> float:
    return float(np.sum(100.0 * (x[1:] - x[:-1] ** 2) ** 2 + (x[:-1] - 1.0) ** 2))


def rastrigin(x: np.ndarray) -> float:
    return float(10.0 * x.size + np.sum(x * x - 10.0 * np.cos(2.0 * np.pi * x)))


def ackley(x: np.ndarray) -> float:
    d = x.size
    first = -20.0 * np.exp(-0.2 * np.sqrt(np.sum(x * x) / d))
    second = -np.exp(np.sum(np.cos(2.0 * np.pi * x)) / d)
    return float(first + second + 20.0 + np.e)


def griewank(x: np.ndarray) -> float:
    indices = np.sqrt(np.arange(1, x.size + 1, dtype=float))
    return float(np.sum(x * x) / 4000.0 - np.prod(np.cos(x / indices)) + 1.0)


CLASSICAL_SPECS = {
    "Sphere": {
        "objective": sphere,
        "lower": -100.0,
        "upper": 100.0,
        "equation": "f(x) = Σᵢ₌₁ᴰ xᵢ²",
        "description": "A smooth bowl-shaped baseline. Every coordinate contributes independently and the objective increases quadratically with distance from the origin.",
        "landscape": "Unimodal bowl",
        "separability": "Separable",
        "convexity": "Strictly convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "The plot uses a representative window around the global optimum; the full search domain is wider.",
    },
    "Rosenbrock": {
        "objective": rosenbrock,
        "lower": -30.0,
        "upper": 30.0,
        "equation": "f(x) = Σᵢ₌₁ᴰ⁻¹ [100(xᵢ₊₁ − xᵢ²)² + (xᵢ − 1)²]",
        "description": "A non-convex function with a narrow, curved valley. The global optimum lies inside the valley, so progress toward the minimum can be difficult despite the simple formula.",
        "landscape": "Narrow curved valley",
        "separability": "Non-separable",
        "convexity": "Non-convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (1, …, 1)",
        "optimum_coordinate": 1.0,
        "visualization_bounds": [-2.5, 2.5],
        "plot_note": "The plot is a 2D slice through the curved valley; the full search domain is [-30, 30] in every coordinate.",
    },
    "Rastrigin": {
        "objective": rastrigin,
        "lower": -5.12,
        "upper": 5.12,
        "equation": "f(x) = 10D + Σᵢ₌₁ᴰ [xᵢ² − 10 cos(2πxᵢ)]",
        "description": "A highly multimodal function with a regular arrangement of local minima. It is useful for examining whether an optimizer can maintain exploration while approaching the global basin.",
        "landscape": "Highly multimodal",
        "separability": "Separable",
        "convexity": "Non-convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-5.12, 5.12],
        "plot_note": "The visualization window matches the full benchmark search interval.",
    },
    "Ackley": {
        "objective": ackley,
        "lower": -32.768,
        "upper": 32.768,
        "equation": "f(x) = −20 exp(−0.2√(Σxᵢ²/D)) − exp(Σcos(2πxᵢ)/D) + 20 + e",
        "description": "A multimodal landscape with many local structures and a broad, relatively flat outer region surrounding a narrow central basin.",
        "landscape": "Multimodal with a flat outer region",
        "separability": "Non-separable",
        "convexity": "Non-convex",
        "smoothness": "Continuous; non-smooth at the origin",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "The plot zooms into a representative central region; the full search domain is wider.",
    },
    "Griewank": {
        "objective": griewank,
        "lower": -600.0,
        "upper": 600.0,
        "equation": "f(x) = 1 + (1/4000)Σxᵢ² − Πᵢ cos(xᵢ/√i)",
        "description": "A multimodal function combining a quadratic term with a product of cosine terms, creating many regularly distributed local minima.",
        "landscape": "Multimodal with regularly spaced minima",
        "separability": "Non-separable (product term)",
        "convexity": "Non-convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-10.0, 10.0],
        "plot_note": "The plot zooms into a representative central region; the full search domain is wider.",
    },
}


def classical_benchmarks(dimension: int = 30) -> dict[str, ContinuousProblem]:
    """Build the five executable classical continuous minimization problems."""
    if dimension < 2:
        raise ValueError("dimension must be >= 2 for the classical benchmark catalog")

    problems: dict[str, ContinuousProblem] = {}
    for name, spec in CLASSICAL_SPECS.items():
        metadata = {
            key: value
            for key, value in spec.items()
            if key not in {"objective", "lower", "upper"}
        }
        problems[name] = ContinuousProblem(
            name=name,
            dimension=dimension,
            lower_bound=spec["lower"],
            upper_bound=spec["upper"],
            objective=spec["objective"],
            optimum=0.0,
            family="classical",
            metadata=metadata,
        )
    return problems
