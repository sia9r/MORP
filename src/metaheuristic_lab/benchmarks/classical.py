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


def schwefel_226(x: np.ndarray) -> float:
    return float(418.9828872724338 * x.size - np.sum(x * np.sin(np.sqrt(np.abs(x)))))


def zakharov(x: np.ndarray) -> float:
    indices = np.arange(1, x.size + 1, dtype=float)
    weighted = 0.5 * float(np.dot(indices, x))
    return float(np.sum(x * x) + weighted**2 + weighted**4)


def levy(x: np.ndarray) -> float:
    w = 1.0 + (x - 1.0) / 4.0
    first = np.sin(np.pi * w[0]) ** 2
    middle = np.sum((w[:-1] - 1.0) ** 2 * (1.0 + 10.0 * np.sin(np.pi * w[:-1] + 1.0) ** 2))
    last = (w[-1] - 1.0) ** 2 * (1.0 + np.sin(2.0 * np.pi * w[-1]) ** 2)
    return float(first + middle + last)


def dixon_price(x: np.ndarray) -> float:
    indices = np.arange(2, x.size + 1, dtype=float)
    terms = indices * (2.0 * x[1:] ** 2 - x[:-1]) ** 2
    return float((x[0] - 1.0) ** 2 + np.sum(terms))


def styblinski_tang(x: np.ndarray) -> float:
    return float(0.5 * np.sum(x**4 - 16.0 * x**2 + 5.0 * x))


def sum_squares(x: np.ndarray) -> float:
    indices = np.arange(1, x.size + 1, dtype=float)
    return float(np.sum(indices * x**2))


def bent_cigar(x: np.ndarray) -> float:
    return float(x[0] ** 2 + 1.0e6 * np.sum(x[1:] ** 2))


def discus(x: np.ndarray) -> float:
    return float(1.0e6 * x[0] ** 2 + np.sum(x[1:] ** 2))


def salomon(x: np.ndarray) -> float:
    radius = float(np.linalg.norm(x))
    return float(1.0 - np.cos(2.0 * np.pi * radius) + 0.1 * radius)


def alpine_one(x: np.ndarray) -> float:
    return float(np.sum(np.abs(x * np.sin(x) + 0.1 * x)))


def happy_cat(x: np.ndarray) -> float:
    squared = float(np.dot(x, x))
    dimension = x.size
    return float(abs(squared - dimension) ** 0.25 + (0.5 * squared + np.sum(x)) / dimension + 0.5)


def elliptic(x: np.ndarray) -> float:
    exponents = np.linspace(0.0, 6.0, x.size)
    return float(np.sum((10.0**exponents) * x**2))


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
    "Schwefel": {
        "objective": schwefel_226,
        "lower": -500.0,
        "upper": 500.0,
        "equation": "f(x) = 418.982887…D − Σ xᵢ sin(√|xᵢ|)",
        "description": "A deceptive multimodal landscape with a distant global optimum and many local minima.",
        "landscape": "Highly multimodal and deceptive",
        "separability": "Separable",
        "convexity": "Non-convex",
        "smoothness": "Continuous; non-smooth at zero coordinates",
        "optimum_position": "xᵢ* ≈ 420.968746 for all i",
        "optimum_coordinate": 420.9687462275036,
        "visualization_bounds": [350.0, 500.0],
        "plot_note": "The view is centered around the distant global optimum; the full search domain is [-500, 500].",
    },
    "Zakharov": {
        "objective": zakharov,
        "lower": -5.0,
        "upper": 10.0,
        "equation": "f(x) = Σxᵢ² + (Σ0.5i·xᵢ)² + (Σ0.5i·xᵢ)⁴",
        "description": "A smooth unimodal function with a coupled quadratic and higher-order term.",
        "landscape": "Unimodal bowl with curved contours",
        "separability": "Non-separable",
        "convexity": "Convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "The plot uses a representative central window.",
    },
    "Levy": {
        "objective": levy,
        "lower": -10.0,
        "upper": 10.0,
        "equation": "f(x) = sin²(πw₁) + Σ(wᵢ−1)²[1+10sin²(πwᵢ+1)] + (wD−1)²[1+sin²(2πwD)]",
        "description": "A multimodal function with a structured set of local minima and a global minimum at the all-ones vector.",
        "landscape": "Multimodal",
        "separability": "Non-separable",
        "convexity": "Non-convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (1, …, 1)",
        "optimum_coordinate": 1.0,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "The plotted slice is centered around the global optimum.",
    },
    "Dixon-Price": {
        "objective": dixon_price,
        "lower": -10.0,
        "upper": 10.0,
        "equation": "f(x) = (x₁−1)² + Σᵢ₌₂ᴰ i(2xᵢ²−xᵢ₋₁)²",
        "description": "A non-separable unimodal test with a curved dependency chain between adjacent coordinates.",
        "landscape": "Unimodal with a curved valley",
        "separability": "Non-separable",
        "convexity": "Non-convex for general D",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "xᵢ* = 2^(−1 + 2^(−(i−1)))",
        "optimum_coordinate": 0.0,
        "optimum_vector_rule": "dixon_price",
        "visualization_bounds": [-2.0, 2.0],
        "plot_note": "The optimum is coordinate-dependent; the surface endpoint fixes all remaining coordinates at their corresponding optimum values.",
    },
    "Styblinski-Tang": {
        "objective": styblinski_tang,
        "lower": -5.0,
        "upper": 5.0,
        "equation": "f(x) = 0.5 Σ(xᵢ⁴ − 16xᵢ² + 5xᵢ)",
        "description": "A separable multimodal polynomial benchmark with a negative global optimum in each coordinate.",
        "landscape": "Multimodal polynomial",
        "separability": "Separable",
        "convexity": "Non-convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "xᵢ* ≈ −2.903534 for all i",
        "optimum_coordinate": -2.903534027771,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "The global minimum value is dimension-dependent and is calculated from the implemented objective at the published coordinate.",
    },
    "Sum Squares": {
        "objective": sum_squares,
        "lower": -10.0,
        "upper": 10.0,
        "equation": "f(x) = Σᵢ₌₁ᴰ i·xᵢ²",
        "description": "A simple separable convex function with coordinate-dependent quadratic weights.",
        "landscape": "Unimodal bowl with anisotropic scaling",
        "separability": "Separable",
        "convexity": "Strictly convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-5.0, 5.0],
        "plot_note": "Coordinate weights make the landscape increasingly steep along later dimensions.",
    },
    "Bent Cigar": {
        "objective": bent_cigar,
        "lower": -100.0,
        "upper": 100.0,
        "equation": "f(x) = x₁² + 10⁶ Σᵢ₌₂ᴰ xᵢ²",
        "description": "A highly ill-conditioned separable quadratic with one shallow axis and steep remaining axes.",
        "landscape": "Unimodal, extremely ill-conditioned",
        "separability": "Separable",
        "convexity": "Strictly convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-2.0, 2.0],
        "plot_note": "The extreme axis scaling is retained; the plotted color range is logarithmically compressed by the UI.",
    },
    "Discus": {
        "objective": discus,
        "lower": -100.0,
        "upper": 100.0,
        "equation": "f(x) = 10⁶x₁² + Σᵢ₌₂ᴰ xᵢ²",
        "description": "A highly ill-conditioned separable quadratic with one steep axis and shallow remaining axes.",
        "landscape": "Unimodal, extremely ill-conditioned",
        "separability": "Separable",
        "convexity": "Strictly convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-2.0, 2.0],
        "plot_note": "The extreme axis scaling is retained; the plotted color range is logarithmically compressed by the UI.",
    },
    "Salomon": {
        "objective": salomon,
        "lower": -100.0,
        "upper": 100.0,
        "equation": "f(x) = 1 − cos(2π‖x‖) + 0.1‖x‖",
        "description": "A radially symmetric multimodal function with concentric ripples around the global optimum.",
        "landscape": "Radially multimodal",
        "separability": "Non-separable",
        "convexity": "Non-convex",
        "smoothness": "Continuous; non-smooth at the origin",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-10.0, 10.0],
        "plot_note": "The plot shows concentric radial structure around the origin.",
    },
    "Alpine 1": {
        "objective": alpine_one,
        "lower": -10.0,
        "upper": 10.0,
        "equation": "f(x) = Σ|xᵢ sin(xᵢ) + 0.1xᵢ|",
        "description": "A separable, nonsmooth multimodal function with oscillatory coordinate-wise structure.",
        "landscape": "Multimodal and nonsmooth",
        "separability": "Separable",
        "convexity": "Non-convex",
        "smoothness": "Continuous; not differentiable at multiple points",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-10.0, 10.0],
        "plot_note": "The plot shows the oscillatory one-dimensional structure along both axes.",
    },
    "HappyCat": {
        "objective": happy_cat,
        "lower": -2.0,
        "upper": 2.0,
        "equation": "f(x) = |Σxᵢ²−D|^(1/4) + (0.5Σxᵢ²+Σxᵢ)/D + 0.5",
        "description": "A non-separable, non-convex benchmark with a global optimum at the all-minus-one vector.",
        "landscape": "Multimodal bowl-like landscape",
        "separability": "Non-separable",
        "convexity": "Non-convex",
        "smoothness": "Continuous; non-smooth where Σxᵢ² = D",
        "optimum_position": "x* = (−1, …, −1)",
        "optimum_coordinate": -1.0,
        "visualization_bounds": [-2.0, 2.0],
        "plot_note": "The function is centered around the all-minus-one global optimum.",
    },
    "Elliptic": {
        "objective": elliptic,
        "lower": -100.0,
        "upper": 100.0,
        "equation": "f(x) = Σᵢ₌₁ᴰ 10^(6(i−1)/(D−1)) xᵢ²",
        "description": "A smooth separable quadratic with a large condition number, useful for testing numerical scaling.",
        "landscape": "Unimodal, ill-conditioned",
        "separability": "Separable",
        "convexity": "Strictly convex",
        "smoothness": "C∞ (smooth everywhere)",
        "optimum_position": "x* = (0, …, 0)",
        "optimum_coordinate": 0.0,
        "visualization_bounds": [-2.0, 2.0],
        "plot_note": "The condition number grows with dimension; plot colors use logarithmic compression.",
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
        optimum_coordinate = float(spec.get("optimum_coordinate", 0.0))
        if spec.get("optimum_vector_rule") == "dixon_price":
            indices = np.arange(0, dimension, dtype=float)
            optimum_vector = np.power(2.0, -1.0 + np.power(2.0, -indices))
            metadata["optimum_vector"] = optimum_vector.tolist()
            metadata["optimum_position"] = "xᵢ* = 2^(−1 + 1/2ⁱ), i = 1,…,D"
        elif name == "Schwefel":
            metadata["optimum_vector"] = np.full(dimension, optimum_coordinate).tolist()
        elif name == "Styblinski-Tang":
            metadata["optimum_vector"] = np.full(dimension, optimum_coordinate).tolist()
        elif name == "HappyCat":
            metadata["optimum_vector"] = np.full(dimension, optimum_coordinate).tolist()
        else:
            metadata["optimum_vector"] = np.full(dimension, optimum_coordinate).tolist()

        optimum = 0.0
        if name in {"Schwefel", "Styblinski-Tang"}:
            optimum = float(spec["objective"](np.asarray(metadata["optimum_vector"], dtype=float)))
        problems[name] = ContinuousProblem(
            name=name,
            dimension=dimension,
            lower_bound=spec["lower"],
            upper_bound=spec["upper"],
            objective=spec["objective"],
            optimum=optimum,
            family="classical",
            metadata=metadata,
        )
    return problems
