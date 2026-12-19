from metaheuristic_lab.benchmarks.opfunu_provider import load_opfunu_cec_benchmarks


def test_bundled_cec_2021_and_2022_load_all_functions_at_d10():
    problems, diagnostics = load_opfunu_cec_benchmarks(10, years=(2021, 2022))

    by_year = {
        year: sorted(
            name for name, problem in problems.items()
            if int(problem.metadata.get("cec_year", -1)) == year
        )
        for year in (2021, 2022)
    }
    assert len(by_year[2021]) == 10
    assert len(by_year[2022]) == 12
    assert by_year[2021][0] == "CEC2021-F01"
    assert by_year[2021][-1] == "CEC2021-F10"
    assert by_year[2022][0] == "CEC2022-F01"
    assert by_year[2022][-1] == "CEC2022-F12"
    assert all(problem.dimension == 10 for problem in problems.values())

    diag = {item["suite"]: item for item in diagnostics}
    assert diag["CEC 2021"]["function_count"] == 10
    assert diag["CEC 2022"]["function_count"] == 12
    assert diag["CEC 2021"]["status"] == "available"
    assert diag["CEC 2022"]["status"] == "available"
