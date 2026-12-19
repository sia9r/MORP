from fastapi.testclient import TestClient
import numpy as np

from metaheuristic_lab.api import app
from metaheuristic_lab.core.problem import ContinuousProblem


def _problem(name, year, function_id, dimension):
    return ContinuousProblem(
        name=name,
        dimension=dimension,
        lower_bound=-100.0,
        upper_bound=100.0,
        objective=lambda x: float(np.dot(x, x) + 1.0),
        optimum=1.0,
        family=f"CEC {year}",
        metadata={
            "suite": f"CEC {year}",
            "suite_id": f"cec-{year}",
            "cec_year": year,
            "function_id": function_id,
            "dimension_fixed": year == 2019,
            "official_dimension": dimension if year == 2019 else None,
            "provider": "test-provider",
        },
    )


def test_cec_catalog_routes_2019_to_official_loader_and_other_years_to_opfunu(monkeypatch):
    import metaheuristic_lab.api as api_module

    generic_calls = []
    def fake_generic(dimension, years):
        generic_calls.append((dimension, years))
        return {
            "CEC2022-F01": _problem("CEC2022-F01", 2022, 1, dimension),
        }, [{"suite": "CEC 2022", "status": "available", "function_count": 1}]

    def fake_official_2019():
        problems = {
            f"CEC2019-F{i:02d}": _problem(
                f"CEC2019-F{i:02d}", 2019, i,
                {1: 9, 2: 16, 3: 18, **{j: 10 for j in range(4, 11)}}[i],
            )
            for i in range(1, 11)
        }
        return problems, {
            "suite": "CEC 2019", "status": "available",
            "expected_count": 10, "loaded_count": 10,
        }

    monkeypatch.setattr(api_module, "load_opfunu_cec_benchmarks", fake_generic)
    monkeypatch.setattr(api_module, "load_pysoa_cec2019_official", fake_official_2019)
    client = TestClient(app)
    response = client.get("/api/v1/cec/catalog?dimension=30&year=2019&year=2022")

    assert response.status_code == 200
    payload = response.json()
    assert generic_calls == [(30, (2022,))]
    assert payload["function_counts_by_year"]["2019"] == 10
    assert payload["function_counts_by_year"]["2022"] == 1
    cec19 = [item for item in payload["functions"] if item["cec_year"] == 2019]
    assert {item["dimension"] for item in cec19} == {9, 10, 16, 18}
    assert sorted(item["function_id"] for item in cec19) == list(range(1, 11))


def test_cec_catalog_supports_cec2022_twelve_function_discovery(monkeypatch):
    import metaheuristic_lab.api as api_module

    def fake_generic(dimension, years):
        assert years == (2022,)
        problems = {
            f"CEC2022-F{i:02d}": _problem(f"CEC2022-F{i:02d}", 2022, i, dimension)
            for i in range(1, 13)
        }
        return problems, [{
            "suite": "CEC 2022", "status": "available",
            "function_count": 12, "discovered_count": 12, "skipped_count": 0,
        }]

    monkeypatch.setattr(api_module, "load_opfunu_cec_benchmarks", fake_generic)
    client = TestClient(app)
    response = client.get("/api/v1/cec/catalog?dimension=10&year=2022")
    assert response.status_code == 200
    payload = response.json()
    assert payload["function_counts_by_year"]["2022"] == 12
    assert payload["function_ids_by_year"]["2022"] == list(range(1, 13))
