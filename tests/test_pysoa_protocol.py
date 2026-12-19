from __future__ import annotations

import pytest

from metaheuristic_lab.research.pysoa_protocol import (
    pysoa_cec2019_official_with_paper_budget,
)


def test_paper_budget_keeps_official_cec2019_geometry():
    plan = pysoa_cec2019_official_with_paper_budget()
    assert plan["runs"] == 30
    assert plan["population_size"] == 30
    assert plan["max_evals_per_run"] == 15_000
    assert plan["nominal_full_population_generations"] == 500
    assert plan["total_runs_for_seven_algorithms"] == 2_100
    assert plan["total_nfe_for_seven_algorithms"] == 31_500_000
    assert plan["exact_paper_table3_replication"] is False
    dims = [item["dimension"] for item in plan["functions"]]
    assert dims == [9, 16, 18, 10, 10, 10, 10, 10, 10, 10]
    assert plan["functions"][0]["bounds"] == [-8192.0, 8192.0]
    assert plan["functions"][1]["bounds"] == [-16384.0, 16384.0]
    assert plan["functions"][2]["bounds"] == [-4.0, 4.0]


@pytest.mark.parametrize("kwargs", [
    {"runs": 0},
    {"population_size": 0},
    {"max_evals": 0},
    {"base_seed": -1},
    {"success_tolerance": -1},
])
def test_invalid_protocol_values_are_rejected(kwargs):
    with pytest.raises(ValueError):
        pysoa_cec2019_official_with_paper_budget(**kwargs)
