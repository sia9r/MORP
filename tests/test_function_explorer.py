# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-96A2C6C094CCA48F

import numpy as np
import pytest
from fastapi.testclient import TestClient

from metaheuristic_lab.api import app
from metaheuristic_lab.benchmarks.classical import CLASSICAL_SPECS, classical_benchmarks

client = TestClient(app)


@pytest.mark.parametrize("name,point", [
    ("Sphere", [0.0, 0.0]),
    ("Rosenbrock", [1.0, 1.0]),
    ("Rastrigin", [0.0, 0.0]),
    ("Ackley", [0.0, 0.0]),
    ("Griewank", [0.0, 0.0]),
])
def test_known_classical_optima(name, point):
    problem = classical_benchmarks(2)[name]
    assert problem.evaluate(point) == pytest.approx(0.0, abs=1e-10)


def test_all_classical_functions_have_explorer_metadata():
    problems = classical_benchmarks(7)
    assert set(problems) == set(CLASSICAL_SPECS)
    required = {
        "equation", "description", "landscape", "separability",
        "convexity", "smoothness", "optimum_position",
        "optimum_coordinate", "visualization_bounds", "plot_note",
    }
    for problem in problems.values():
        assert required.issubset(problem.metadata)
        assert problem.dimension == 7


def test_benchmark_catalog_api_exposes_equations_and_properties():
    response = client.get("/api/v1/benchmarks?dimension=12")
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 5
    sphere = next(row for row in rows if row["name"] == "Sphere")
    assert sphere["equation"] == "f(x) = Σᵢ₌₁ᴰ xᵢ²"
    assert sphere["landscape"] == "Unimodal bowl"
    assert sphere["optimum_position"] == "x* = (0, …, 0)"
    assert sphere["dimension"] == 12


def test_surface_api_returns_finite_dimension_aware_slice():
    response = client.get(
        "/api/v1/benchmarks/Rosenbrock/surface?dimension=6&resolution=17"
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["dimension"] == 6
    assert payload["resolution"] == 17
    assert len(payload["x_axis"]) == 17
    assert len(payload["y_axis"]) == 17
    assert len(payload["z_grid"]) == 17
    assert all(len(row) == 17 for row in payload["z_grid"])
    assert np.isfinite(np.asarray(payload["z_grid"], dtype=float)).all()
    assert payload["fixed_coordinate"] == 1.0
    assert "x3…xD" in payload["fixed_coordinates_text"]
    # The global optimum (x1, x2)=(1, 1) is included in this even-sized grid only
    # approximately; the exact objective is still finite and the grid has a minimum.
    assert payload["minimum"] >= 0.0


def test_surface_api_unknown_function_and_resolution_validation():
    missing = client.get("/api/v1/benchmarks/NotAFunction/surface")
    assert missing.status_code == 404
    invalid_resolution = client.get(
        "/api/v1/benchmarks/Sphere/surface?dimension=2&resolution=5"
    )
    assert invalid_resolution.status_code == 422


def test_classical_catalog_requires_dimension_at_least_two():
    with pytest.raises(ValueError, match="dimension must be >= 2"):
        classical_benchmarks(1)
    response = client.get("/api/v1/benchmarks?dimension=1")
    assert response.status_code == 422


@pytest.mark.parametrize("name", ["Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Griewank"])
def test_surface_api_all_five_functions_returns_finite_values(name):
    response = client.get(
        f"/api/v1/benchmarks/{name}/surface?dimension=5&resolution=11"
    )
    assert response.status_code == 200
    payload = response.json()
    grid = np.asarray(payload["z_grid"], dtype=float)
    assert grid.shape == (11, 11)
    assert np.isfinite(grid).all()
    assert payload["minimum"] >= -1e-10
    assert payload["maximum"] >= payload["minimum"]
