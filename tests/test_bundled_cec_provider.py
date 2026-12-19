from metaheuristic_lab.benchmarks.opfunu_provider import (
    cec_provider_info,
    load_opfunu_cec_benchmarks,
)
from metaheuristic_lab.benchmarks.pysoa_cec import load_pysoa_cec2019_official


def test_opfunu_core_is_bundled_and_available_without_network_install():
    info = cec_provider_info()
    assert info["available"] is True
    assert info["distribution"] == "opfunu-core"
    assert info["version"] == "2026.0"
    assert "vendored" in info["license"]


def test_official_cec2019_functions_are_all_loaded_at_their_fixed_dimensions():
    problems, diagnostic = load_pysoa_cec2019_official()
    assert diagnostic["status"] == "available"
    assert len(problems) == 10
    assert {problem.dimension for problem in problems.values()} == {9, 10, 16, 18}
    assert all(problem.metadata["provider_bounds_match_official"] for problem in problems.values())


def test_cec2022_full_twelve_functions_load_at_supported_dimension():
    problems, diagnostics = load_opfunu_cec_benchmarks(10, years=(2022,))
    assert len(problems) == 12
    assert diagnostics[0]["status"] == "available"


def test_cec2021_full_ten_functions_load_at_supported_dimension():
    problems, diagnostics = load_opfunu_cec_benchmarks(10, years=(2021,))
    assert len(problems) == 10
    assert diagnostics[0]["status"] == "available"


def test_cec2008_seventh_function_is_not_dropped_for_missing_reference_vector():
    problems, diagnostics = load_opfunu_cec_benchmarks(30, years=(2008,))
    assert len(problems) == 7
    assert diagnostics[0]["status"] == "available"
    assert problems["CEC2008-F07"].metadata["reference_validation"].startswith("scalar f_global only")


def test_cec2010_full_suite_requires_dimension_100():
    problems, diagnostics = load_opfunu_cec_benchmarks(100, years=(2010,))
    assert len(problems) == 20
    assert diagnostics[0]["status"] == "available"


def test_cec2017_provider_gap_is_reported_instead_of_claiming_full_coverage():
    problems, diagnostics = load_opfunu_cec_benchmarks(30, years=(2017,))
    assert len(problems) == 28
    assert diagnostics[0]["status"] == "partial"
    assert any("F30" in item["reason"] for item in diagnostics[0]["skipped_functions"])



def test_cec2017_is_partial_because_uploaded_wheel_lacks_official_f30():
    problems, diagnostics = load_opfunu_cec_benchmarks(30, years=(2017,))
    assert len(problems) == 28
    assert diagnostics[0]["status"] == "partial"
    assert diagnostics[0]["discovered_count"] == 30
    assert diagnostics[0]["skipped_count"] == 2


def test_suite_status_discloses_dimension_requirements_and_bundled_license():
    from metaheuristic_lab.benchmarks.registry import get_benchmark_suite_status

    rows = {row["id"]: row for row in get_benchmark_suite_status(30)}
    assert rows["cec-2010"]["dimension_options"] == [100]
    assert rows["cec-2022"]["dimension_options"] == [10, 20]
    assert "Bundled OPFUNU-core" in rows["cec-2022"]["provider"]
    assert "GPL-3.0-only" in rows["cec-2022"]["license_note"]


def test_launcher_provider_check_never_runs_pip():
    from metaheuristic_lab import launcher

    assert launcher._cec_provider_ready() is True
    assert launcher._ensure_cec_provider(skip_install=False) == 0
