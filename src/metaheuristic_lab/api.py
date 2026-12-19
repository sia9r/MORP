# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-56EA12A8AA9641D5

from __future__ import annotations

import json
import re
import inspect
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.algorithms.catalog import ALGORITHM_CATALOG, algorithm_record, normalize_parameters
from metaheuristic_lab.algorithms.profiles import AlgorithmProfileStore
from metaheuristic_lab.metadata import (
    TAG_SCHEMA_VERSION,
    benchmark_record,
    filter_records,
    tag_catalog,
)
from metaheuristic_lab.benchmarks.pysoa_cec import load_pysoa_cec2019_official
from metaheuristic_lab.benchmarks.registry import (
    get_benchmark_registry,
    get_benchmark_suite_status,
    get_benchmark_plugin_diagnostics,
)
from metaheuristic_lab.benchmarks.opfunu_provider import (
    SUPPORTED_CEC_YEARS,
    cec_provider_info,
    load_opfunu_cec_benchmarks,
)
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.experiments.jobs import ExperimentJobManager
from metaheuristic_lab.experiments.operations import ResearchOperations
from metaheuristic_lab.experiments.planner import build_experiment_plan, normalize_dimensions
from metaheuristic_lab.experiments.presets import ExperimentPresetStore
from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired, friedman_test, holm_adjust
from metaheuristic_lab.statistics.analytics import analyze_experiment_directory
from metaheuristic_lab.statistics.multiobjective import evaluate_pareto_quality
from metaheuristic_lab.provenance import build_manifest, verify_manifest, write_manifest
from metaheuristic_lab.reporting.proofmark import generate_research_report, verify_research_report
from metaheuristic_lab.engineering.registry import get_engineering_registry
from metaheuristic_lab.plugins.manager import PluginManager
from metaheuristic_lab.engineering.store import load_custom_problems, save_custom_definition
from metaheuristic_lab.engineering.solver import solve_engineering_problem
from metaheuristic_lab.engineering.multiobjective import run_nsga2
from metaheuristic_lab.research.studies import run_research_study
from metaheuristic_lab.algorithm_studio import (AlgorithmProjectStore, OPERATORS, convert_matlab_subset,
    validate_algorithm_source, generate_composed_algorithm)

ROOT = Path(__file__).resolve().parents[2]
app = FastAPI(title="MORP API", version="1.7.0")
job_manager = ExperimentJobManager(ROOT)
research_ops = ResearchOperations(ROOT, job_manager)
profile_store = AlgorithmProfileStore(ROOT)
preset_store = ExperimentPresetStore(ROOT)
plugin_manager = PluginManager(ROOT)
algorithm_project_store = AlgorithmProjectStore(ROOT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class EvalRequest(BaseModel):
    dimension: int = Field(default=30, ge=2, le=10000)
    x: list[float]


class PairRequest(BaseModel):
    a: list[float]
    b: list[float]


class FriedmanRequest(BaseModel):
    samples: list[list[float]]


class PValuesRequest(BaseModel):
    p_values: list[float] = Field(min_length=1)


class ExperimentRequest(BaseModel):
    algorithms: list[str] = Field(min_length=1)
    benchmarks: list[str] = Field(min_length=1)
    dimension: int = Field(default=30, ge=2, le=10000)
    dimensions: list[int] | None = Field(default=None, min_length=1, max_length=20)
    algorithm_parameters: dict[str, dict[str, int | float | bool | str]] = Field(default_factory=dict)
    runs: int = Field(default=5, ge=1, le=1000)
    max_evals: int = Field(default=15000, ge=1, le=10_000_000)
    population_size: int = Field(default=30, ge=2, le=10000)
    seed: int = 2026
    experiment_name: str = Field(default="experiment", min_length=1, max_length=64)
    success_tolerance: float = Field(default=1e-8, ge=0)
    workers: int = Field(default=1, ge=1, le=16)



class ExperimentPresetRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=500)
    tags: list[str] = Field(default_factory=list, max_length=12)
    config: dict[str, Any]


class PluginStateRequest(BaseModel):
    group: Literal["algorithms", "benchmarks", "engineering"]
    name: str = Field(min_length=1, max_length=160)
    enabled: bool


class AlgorithmProfileRequest(BaseModel):
    name: str = Field(min_length=2, max_length=48)
    base_algorithm: str
    parameters: dict[str, int | float]


class AlgorithmProfileUpdateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=48)
    parameters: dict[str, int | float]



class AblationRequest(BaseModel):
    experiment_name: str = Field(default="pso_ablation", min_length=1, max_length=64)
    benchmarks: list[str] = Field(min_length=1)
    dimension: int = Field(default=30, ge=2, le=10000)
    runs: int = Field(default=10, ge=2, le=1000)
    max_evals: int = Field(default=15000, ge=2, le=10_000_000)
    population_size: int = Field(default=30, ge=2, le=10000)
    seed: int = 2026
    success_tolerance: float = Field(default=1e-8, ge=0)
    inertia_start: float = Field(default=0.9, ge=0, le=1.5)
    inertia_end: float = Field(default=0.4, ge=0, le=1.5)
    cognitive: float = Field(default=2.0, ge=0, le=10)
    social: float = Field(default=2.0, ge=0, le=10)
    profile_id: str | None = None
    workers: int = Field(default=1, ge=1, le=16)



class ResearchStudyRequest(BaseModel):
    study_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{12}$")
    study_type: Literal["sensitivity", "tuning", "interaction", "ablation", "robustness"]
    algorithm: str = Field(min_length=1, max_length=100)
    benchmark: str = Field(min_length=1, max_length=100)
    dimension: int = Field(default=30, ge=2, le=10000)
    max_evals: int = Field(default=5000, ge=4, le=2_000_000)
    population_size: int = Field(default=30, ge=2, le=5000)
    runs: int = Field(default=5, ge=2, le=200)
    seed: int = 2026
    workers: int = Field(default=1, ge=1, le=16)
    confidence: float = Field(default=0.95, ge=0.8, lt=1.0)
    success_tolerance: float = Field(default=1e-8, ge=0)
    parameter: str | None = None
    values: list[int | float] | None = None
    parameter_space: dict[str, list[int | float]] | None = None
    trials: int = Field(default=20, ge=1, le=200)
    parameter_a: str | None = None
    values_a: list[int | float] | None = None
    parameter_b: str | None = None
    values_b: list[int | float] | None = None
    variants: list[dict[str, Any]] | None = None
    parameters: dict[str, int | float] | None = None
    seeds: list[int] | None = None


class EngineeringSolveRequest(BaseModel):
    problem_id: str = Field(min_length=1, max_length=100)
    algorithm: str = "PSO"
    seed: int = 2026
    max_evals: int = Field(default=10000, ge=1, le=2_000_000)
    population_size: int = Field(default=40, ge=2, le=5000)
    penalty_method: Literal["static", "adaptive", "death"] = "adaptive"
    penalty_factor: float = Field(default=1000.0, gt=0, le=1e9)


class EngineeringNSGA2Request(BaseModel):
    problem_id: str = Field(default="welded_beam", min_length=1, max_length=100)
    seed: int = 2026
    max_evals: int = Field(default=8000, ge=4, le=2_000_000)
    population_size: int = Field(default=80, ge=4, le=5000)
    crossover_probability: float = Field(default=0.9, ge=0, le=1)
    mutation_probability: float | None = Field(default=None, ge=0, le=1)
    reference_point: list[float] | None = Field(default=None, min_length=2, max_length=5)


class MultiObjectiveMetricsRequest(BaseModel):
    approximation: list[list[float]] = Field(min_length=1, max_length=10000)
    reference_point: list[float] | None = Field(default=None, min_length=1, max_length=5)
    reference_front: list[list[float]] | None = Field(default=None, min_length=1, max_length=10000)
    seed: int = 2026
    samples: int = Field(default=100000, ge=1000, le=2000000)


class CustomEngineeringProblemRequest(BaseModel):
    problem: dict[str, Any]


class AlgorithmProjectCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=2000)
    base_algorithm: str = Field(default="", max_length=100)
    source_code: str = Field(default="", max_length=1_000_000)


class AlgorithmProjectVersionRequest(BaseModel):
    source_code: str = Field(min_length=1, max_length=1_000_000)
    note: str = Field(default="", max_length=2000)


class AlgorithmProjectComponentsRequest(BaseModel):
    components: dict[str, Any]


class MatlabConvertRequest(BaseModel):
    source_code: str = Field(min_length=1, max_length=1_000_000)


class AlgorithmSourceRequest(BaseModel):
    source_code: str = Field(min_length=1, max_length=1_000_000)


class AlgorithmGenerateRequest(BaseModel):
    components: dict[str, Any]
    class_name: str = Field(default="ComposedOptimizer", min_length=1, max_length=80)


class EquivalenceRequest(BaseModel):
    reference_outputs: list[float] = Field(min_length=1, max_length=10000)
    candidate_outputs: list[float] = Field(min_length=1, max_length=10000)
    absolute_tolerance: float = Field(default=1e-8, ge=0)
    relative_tolerance: float = Field(default=1e-6, ge=0)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/api/v1/meta")
def meta():
    return json.loads((ROOT / "configs/project.json").read_text(encoding="utf-8"))


@app.get("/api/v1/provenance/project")
def project_provenance():
    """Return a live source-tree fingerprint; this snapshot is not a signed release."""
    manifest = build_manifest(ROOT, artifact_type="source_tree_snapshot")
    return {
        "status": "live_snapshot_unsigned",
        "integrity_scope": "current files beneath the project root, excluding build/runtime directories",
        "manifest": manifest,
    }


@app.get("/api/v1/provenance/jobs/{job_id}")
def experiment_provenance(job_id: str):
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    if state.get("status") != "completed":
        raise HTTPException(409, "Provenance is available after the experiment completes")
    result = verify_manifest(state["output_dir"])
    if result.get("status") == "manifest_missing":
        result["status"] = "legacy_untracked"
        result["message"] = "This experiment predates MORP v0.7.0 provenance manifests."
    return result


def _algorithm_api_records() -> list[dict[str, Any]]:
    registry = get_algorithm_registry()
    records: list[dict[str, Any]] = []
    registry_records = {item["id"]: item for item in registry.records()}
    for name in registry.names():
        if name in ALGORITHM_CATALOG:
            record = algorithm_record(name)
            info = registry.info(name)
            record["tags"] = list(info.tags)
            record["capabilities"] = dict(info.capabilities or {})
            record["parameter_schema"] = [dict(item) for item in info.parameters]
            record["source"] = info.source
        else:
            record = dict(registry_records[name])
        records.append(record)
    records.extend(profile_store.list())
    return records


def _benchmark_api_records(
    dimension: int,
    cec_years: list[int] | None = None,
    *,
    include_cec: bool = False,
    include_pysoa_classical: bool = False,
) -> list[dict[str, Any]]:
    selected_years = tuple(cec_years) if cec_years else None
    registry = get_benchmark_registry(
        dimension,
        cec_years=selected_years,
        include_opfunu=(include_cec or bool(selected_years)),
        include_pysoa_classical=include_pysoa_classical,
    )
    return [benchmark_record(problem) for problem in registry.values()]


def _engineering_api_records() -> list[dict[str, Any]]:
    registry = get_engineering_registry()
    records = [
        problem.metadata(source=registry.source_for(problem.id))
        for problem in registry.list()
    ]
    custom = load_custom_problems(ROOT / "configs" / "custom_engineering_problems.json")
    records.extend(problem.metadata(source="custom") for problem in custom)
    return records


@app.get("/api/v1/algorithms")
def algorithms(
    q: str | None = None,
    tag: list[str] = Query(default=[]),
    tag_match: Literal["any", "all"] = "any",
    family: str | None = None,
):
    """List algorithms and profiles with common tags and capability metadata."""
    records = _algorithm_api_records()
    try:
        return filter_records(
            records, query=q, tags=tag, tag_match=tag_match, family=family
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/algorithms/{algorithm_id}")
def algorithm_detail(algorithm_id: str):
    record = next(
        (item for item in _algorithm_api_records() if item["id"] == algorithm_id),
        None,
    )
    if record is None:
        raise HTTPException(404, "Algorithm or profile not found")
    return record


@app.post("/api/v1/algorithm-profiles", status_code=201)
def create_algorithm_profile(req: AlgorithmProfileRequest):
    try:
        return profile_store.create(req.name, req.base_algorithm, req.parameters)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.put("/api/v1/algorithm-profiles/{profile_id}")
def update_algorithm_profile(profile_id: str, req: AlgorithmProfileUpdateRequest):
    try:
        profile = profile_store.update(profile_id, req.name, req.parameters)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if profile is None:
        raise HTTPException(404, "Algorithm profile not found")
    return profile


@app.delete("/api/v1/algorithm-profiles/{profile_id}")
def delete_algorithm_profile(profile_id: str):
    if not profile_store.delete(profile_id):
        raise HTTPException(404, "Algorithm profile not found")
    return {"deleted": True, "id": profile_id}


@app.get("/api/v1/algorithm-studio/operators")
def algorithm_studio_operators():
    return {"operators": OPERATORS, "execution_policy": "Imported user source is stored and syntax-checked, not executed by the API."}


@app.get("/api/v1/algorithm-studio/projects")
def algorithm_studio_projects():
    return algorithm_project_store.list()


@app.post("/api/v1/algorithm-studio/projects", status_code=201)
def create_algorithm_studio_project(req: AlgorithmProjectCreateRequest):
    try:
        return algorithm_project_store.create(req.name, req.description, req.base_algorithm, req.source_code)
    except (ValueError, SyntaxError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/algorithm-studio/projects/{project_id}")
def get_algorithm_studio_project(project_id: str):
    try:
        record = algorithm_project_store.get(project_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if record is None: raise HTTPException(404, "Algorithm project not found")
    return {**record, "source_code": algorithm_project_store.source(project_id),
            "workspace_path": str((algorithm_project_store.root / project_id).resolve())}


@app.post("/api/v1/algorithm-studio/projects/{project_id}/versions", status_code=201)
def save_algorithm_studio_version(project_id: str, req: AlgorithmProjectVersionRequest):
    try: return algorithm_project_store.save_version(project_id, req.source_code, req.note)
    except KeyError as exc: raise HTTPException(404, "Algorithm project or version not found") from exc
    except (ValueError, SyntaxError) as exc: raise HTTPException(422, str(exc)) from exc


@app.put("/api/v1/algorithm-studio/projects/{project_id}/components")
def save_algorithm_studio_components(project_id: str, req: AlgorithmProjectComponentsRequest):
    try: return algorithm_project_store.set_components(project_id, req.components)
    except KeyError as exc: raise HTTPException(404, "Algorithm project not found") from exc
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/algorithm-studio/projects/{project_id}/export")
def export_algorithm_studio_project(project_id: str):
    import tempfile
    try:
        record = algorithm_project_store.get(project_id)
        if record is None: raise HTTPException(404, "Algorithm project not found")
        destination = Path(tempfile.gettempdir()) / f"{project_id}.zip"
        algorithm_project_store.export_zip(project_id, destination)
        return FileResponse(destination, filename=f"{project_id}.zip", media_type="application/zip")
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc


@app.post("/api/v1/algorithm-studio/validate")
def validate_algorithm_studio_source(req: AlgorithmSourceRequest):
    try: return validate_algorithm_source(req.source_code)
    except (ValueError, SyntaxError) as exc: raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/algorithm-studio/generate")
def generate_algorithm_studio_source(req: AlgorithmGenerateRequest):
    try:
        code = generate_composed_algorithm(req.components, req.class_name)
        compile(code, "morp_composed_algorithm.py", "exec")
        return {"source_code": code, "syntax_valid": True,
                "execution_status": "not_executed",
                "scientific_note": "Generated composition is a starting method. Validate it experimentally before making research claims."}
    except (ValueError, SyntaxError) as exc: raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/algorithm-studio/analyze")
def analyze_algorithm_studio_source(req: AlgorithmSourceRequest):
    import os
    import urllib.request
    try: static = validate_algorithm_source(req.source_code)
    except (ValueError, SyntaxError) as exc: raise HTTPException(422, str(exc)) from exc
    api_key=os.getenv("MORP_AI_API_KEY")
    if not api_key:
        return {"provider_status":"not_configured", "static_analysis":static,
                "message":"Set MORP_AI_API_KEY and optionally MORP_AI_BASE_URL / MORP_AI_MODEL to enable opt-in AI review. No source was transmitted."}
    base=os.getenv("MORP_AI_BASE_URL","https://api.openai.com/v1/chat/completions").rstrip("/")
    model=os.getenv("MORP_AI_MODEL","gpt-4.1-mini")
    payload={"model":model,"messages":[{"role":"system","content":"Review optimization algorithm source for correctness risks, missing evaluation-budget handling, bounds handling, reproducibility, complexity, and missing scientific citations. Do not claim proof of correctness. Return concise structured Markdown."},{"role":"user","content":req.source_code}],"temperature":0.1}
    request=urllib.request.Request(base,data=json.dumps(payload).encode(),headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(request,timeout=45) as response: result=json.loads(response.read().decode())
        content=result.get("choices",[{}])[0].get("message",{}).get("content","")
        return {"provider_status":"completed","model":model,"static_analysis":static,"review":content}
    except Exception as exc:
        return {"provider_status":"error","static_analysis":static,"message":f"AI provider request failed: {type(exc).__name__}: {exc}"}


@app.post("/api/v1/converters/validate-equivalence")
def validate_converted_equivalence(req: EquivalenceRequest):
    if len(req.reference_outputs) != len(req.candidate_outputs):
        raise HTTPException(422, "Reference and candidate output lengths must match")
    reference=np.asarray(req.reference_outputs,dtype=float); candidate=np.asarray(req.candidate_outputs,dtype=float)
    if not np.all(np.isfinite(reference)) or not np.all(np.isfinite(candidate)):
        raise HTTPException(422, "Outputs must contain only finite numbers")
    difference=np.abs(reference-candidate)
    denominator=np.maximum(np.abs(reference),np.finfo(float).tiny)
    relative=difference/denominator
    matches=np.isclose(reference,candidate,atol=req.absolute_tolerance,rtol=req.relative_tolerance)
    return {"status":"passed" if bool(np.all(matches)) else "failed",
            "equivalence_scope":"provided paired test outputs only",
            "sample_count":len(reference),"matched_count":int(matches.sum()),
            "max_absolute_error":float(difference.max()),"max_relative_error":float(relative.max()),
            "absolute_tolerance":req.absolute_tolerance,"relative_tolerance":req.relative_tolerance,
            "global_equivalence_proven":False,
            "note":"Passing finite test vectors is evidence for these cases only; it is not a proof of equivalence for all inputs."}


@app.post("/api/v1/converters/matlab-to-python")
def convert_matlab_to_python(req: MatlabConvertRequest):
    try: return convert_matlab_subset(req.source_code)
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/benchmarks")
def benchmarks(
    dimension: int = Query(default=30, ge=2, le=10000),
    cec_year: list[int] | None = Query(default=None),
    include_cec: bool = False,
    include_pysoa_classical: bool = False,
    q: str | None = None,
    tag: list[str] = Query(default=[]),
    tag_match: Literal["any", "all"] = "any",
    suite: list[str] | None = Query(default=None),
    function_id: list[int] | None = Query(default=None),
    track: list[str] | None = Query(default=None),
    landscape: list[str] | None = Query(default=None),
    separability: list[str] | None = Query(default=None),
):
    """List executable benchmarks with multi-suite and CEC metadata filters."""
    selected_years = cec_year or None
    if selected_years:
        unsupported = sorted(set(selected_years) - set(SUPPORTED_CEC_YEARS))
        if unsupported:
            raise HTTPException(
                422,
                f"unsupported CEC years: {unsupported}; supported years are {list(SUPPORTED_CEC_YEARS)}",
            )
    records = _benchmark_api_records(
        dimension, selected_years, include_cec=include_cec,
        include_pysoa_classical=include_pysoa_classical,
    )
    try:
        records = filter_records(
            records, query=q, tags=tag, tag_match=tag_match
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    if suite:
        requested_suites = {str(value).strip().casefold() for value in suite}
        records = [item for item in records if (
            str(item.get("suite", "")).casefold() in requested_suites
            or str(item.get("suite_id", "")).casefold() in requested_suites
        )]
    if function_id:
        requested_ids = set(function_id)
        records = [item for item in records if item.get("function_id") in requested_ids]
    if track:
        requested_tracks = {str(value).strip().casefold() for value in track}
        records = [item for item in records if str(item.get("track") or "").casefold() in requested_tracks]
    if landscape:
        requested_landscapes = {str(value).strip().casefold() for value in landscape}
        records = [item for item in records if str(item.get("landscape", "")).casefold() in requested_landscapes]
    if separability:
        requested_separability = {str(value).strip().casefold() for value in separability}
        records = [item for item in records if str(item.get("separability", "")).casefold() in requested_separability]
    return records


@app.get("/api/v1/benchmarks/suites")
def benchmark_suites(
    dimension: int = Query(default=30, ge=2, le=10000),
    cec_year: list[int] | None = Query(default=None),
):
    """Report available suite status, optionally limited to selected CEC years."""
    selected_years = cec_year or None
    if selected_years:
        unsupported = sorted(set(selected_years) - set(SUPPORTED_CEC_YEARS))
        if unsupported:
            raise HTTPException(422, f"unsupported CEC years: {unsupported}")
    return get_benchmark_suite_status(dimension, cec_years=tuple(selected_years) if selected_years else None)


@app.get("/api/v1/metadata/tags")
def metadata_tags(
    entity_type: Literal["all", "algorithm", "benchmark", "engineering"] = "all",
    dimension: int = Query(default=30, ge=2, le=10000),
):
    """Return the shared, discoverable tag taxonomy plus extension-defined tags."""
    records: list[dict[str, Any]] = []
    if entity_type in {"all", "algorithm"}:
        records.extend(_algorithm_api_records())
    if entity_type in {"all", "benchmark"}:
        records.extend(_benchmark_api_records(dimension))
    if entity_type in {"all", "engineering"}:
        records.extend(_engineering_api_records())
    return tag_catalog(entity_type=entity_type, records=records)


@app.get("/api/v1/registry/overview")
def registry_overview(
    dimension: int = Query(default=30, ge=2, le=10000),
):
    """Return a single discovery snapshot for GUI explorers and experiment builders."""
    algorithms_found = _algorithm_api_records()
    benchmarks_found = _benchmark_api_records(dimension)
    engineering_found = _engineering_api_records()
    tags = tag_catalog(
        entity_type="all",
        records=algorithms_found + benchmarks_found + engineering_found,
    )
    return {
        "schema_version": TAG_SCHEMA_VERSION,
        "project_version": app.version,
        "dimension": dimension,
        "counts": {
            "algorithms": len(algorithms_found),
            "benchmarks": len(benchmarks_found),
            "engineering_problems": len(engineering_found),
        },
        "algorithms": algorithms_found,
        "benchmarks": benchmarks_found,
        "engineering_problems": engineering_found,
        "benchmark_suites": get_benchmark_suite_status(dimension),
        "tag_catalog": tags,
    }


@app.get("/api/v1/cec/catalog")
def cec_catalog(
    dimension: int = Query(default=30, ge=2, le=10000),
    year: list[int] | None = Query(default=None),
    function_id: list[int] | None = Query(default=None),
    track: list[str] | None = Query(default=None),
    tag: list[str] = Query(default=[]),
    tag_match: Literal["any", "all"] = "any",
    q: str | None = None,
):
    """Discover selected CEC years, tracks and function-level provider metadata."""
    selected_years = tuple(dict.fromkeys(year or ()))
    unsupported = sorted(set(selected_years) - set(SUPPORTED_CEC_YEARS))
    if unsupported:
        raise HTTPException(
            422,
            f"unsupported CEC years: {unsupported}; supported years are {list(SUPPORTED_CEC_YEARS)}",
        )
    provider = cec_provider_info()
    functions: list[dict[str, Any]] = []
    diagnostics: list[dict[str, Any]] = []
    if selected_years:
        # CEC-2019 100-Digit Challenge is not a same-dimension suite:
        # F1/F2/F3 use D=9/16/18 and F4-F10 use D=10. Load it through
        # MORP's official per-function adapter; all other years use OPFUNU's
        # requested-dimension discovery.
        generic_years = tuple(value for value in selected_years if value != 2019)
        if generic_years:
            loaded, generic_diagnostics = load_opfunu_cec_benchmarks(
                dimension, years=generic_years
            )
            functions.extend(benchmark_record(problem) for problem in loaded.values())
            diagnostics.extend(generic_diagnostics)
        if 2019 in selected_years:
            cec2019, cec2019_diagnostic = load_pysoa_cec2019_official()
            functions.extend(benchmark_record(problem) for problem in cec2019.values())
            cec2019_diagnostic = dict(cec2019_diagnostic)
            cec2019_diagnostic.setdefault("function_count", int(cec2019_diagnostic.get("loaded_count", len(cec2019))))
            cec2019_diagnostic.setdefault("discovered_count", int(cec2019_diagnostic.get("expected_count", 10)))
            cec2019_diagnostic.setdefault(
                "skipped_count",
                max(0, int(cec2019_diagnostic.get("expected_count", 10)) - len(cec2019)),
            )
            cec2019_diagnostic.setdefault(
                "message",
                f"{len(cec2019)} of {int(cec2019_diagnostic.get('expected_count', 10))} official CEC 2019 functions loaded at their prescribed dimensions.",
            )
            diagnostics.append(cec2019_diagnostic)
    tracks = sorted({
        str(item["track"])
        for item in functions
        if item.get("track")
    })
    all_functions = list(functions)
    try:
        functions = filter_records(
            functions, query=q, tags=tag, tag_match=tag_match
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if function_id:
        requested_ids = set(function_id)
        functions = [item for item in functions if item.get("function_id") in requested_ids]
    if track:
        requested_tracks = {str(value).strip().casefold() for value in track}
        functions = [item for item in functions if str(item.get("track") or "").casefold() in requested_tracks]
    function_counts_by_year = {
        str(selected_year): sum(1 for item in functions if item.get("cec_year") == selected_year)
        for selected_year in selected_years
    }
    function_ids_by_year = {
        str(selected_year): sorted({
            int(item["function_id"]) for item in all_functions
            if item.get("cec_year") == selected_year and item.get("function_id") is not None
        })
        for selected_year in selected_years
    }
    return {
        "schema_version": TAG_SCHEMA_VERSION,
        "provider": provider,
        "supported_years": list(SUPPORTED_CEC_YEARS),
        "selected_years": list(selected_years),
        "dimension": dimension,
        "functions": functions,
        "function_counts_by_year": function_counts_by_year,
        "function_ids_by_year": function_ids_by_year,
        "tracks": tracks,
        "track_metadata_available": bool(tracks),
        "track_note": (
            "Tracks are listed only when the installed provider declares track metadata."
            if not tracks else
            "Track labels are supplied by the installed provider; MORP does not infer missing tracks."
        ),
        "diagnostics": diagnostics,
    }


@app.get("/api/v1/plugins")
def plugins():
    """List installed MORP entry-point plugins and their local activation state."""
    algorithm_registry = get_algorithm_registry()
    get_benchmark_registry(30, include_opfunu=False)
    engineering_registry = get_engineering_registry()
    return {
        "plugins": plugin_manager.list_plugins(),
        "algorithm_plugins": algorithm_registry.plugin_diagnostics,
        "benchmark_plugins": get_benchmark_plugin_diagnostics(),
        "engineering_plugins": engineering_registry.plugin_diagnostics,
        "benchmark_suites": get_benchmark_suite_status(30),
        "entry_point_groups": {
            "algorithms": "morp.algorithms",
            "benchmarks": "morp.benchmarks",
            "engineering": "morp.engineering",
        },
        "management": {
            "install_supported": False,
            "activation_policy": "local project policy; applies on the next registry discovery",
            "policy_storage": "results/plugin_policy.json",
        },
    }


@app.post("/api/v1/plugins/state")
def update_plugin_state(req: PluginStateRequest):
    """Enable or disable an installed plugin without installing or evaluating new code."""
    try:
        record = plugin_manager.set_enabled(req.group, req.name, req.enabled)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "plugin": record,
        "effective_from": "next registry discovery",
        "note": "Already-running jobs are not interrupted. Plugin packages are not installed or removed by this action.",
    }


@app.get("/api/v1/benchmarks/{name}/surface")
def benchmark_surface(
    name: str,
    dimension: int = Query(default=30, ge=2, le=10000),
    resolution: int = Query(default=31, ge=11, le=61),
    include_pysoa_classical: bool = False,
):
    """Return a 2D slice of an executable D-dimensional benchmark.

    The first two coordinates vary across the plot. Remaining coordinates are
    fixed at the declared reference vector when available, otherwise at the
    bounds midpoint. The fallback is not represented as a global optimum.
    """
    registry = get_benchmark_registry(dimension, include_opfunu=True, include_pysoa_classical=include_pysoa_classical)
    if name not in registry:
        raise HTTPException(404, f"Unknown benchmark: {name}")

    problem = registry[name]
    details = problem.metadata
    lower, upper = problem.bounds()
    plot_lower, plot_upper = details.get(
        "visualization_bounds",
        [float(np.min(lower)), float(np.max(upper))],
    )
    axis = np.linspace(float(plot_lower), float(plot_upper), resolution)
    declared_vector = details.get("optimum_vector")
    optimum_vector = (
        np.asarray(declared_vector, dtype=float)
        if declared_vector is not None
        else np.asarray([], dtype=float)
    )
    if optimum_vector.shape == (dimension,) and np.all(np.isfinite(optimum_vector)):
        base = optimum_vector.copy()
        reference_vector_source = "declared reference/optimum vector"
    else:
        base = (lower + upper) / 2.0
        reference_vector_source = "bounds midpoint (no compatible reference vector supplied)"
    plot_note = str(details.get("plot_note", "No additional plot note supplied."))

    z_grid = []
    for y_value in axis:
        row = []
        for x_value in axis:
            point = base.copy()
            point[0] = float(x_value)
            point[1] = float(y_value)
            row.append(problem.evaluate(point))
        z_grid.append(row)

    values = np.asarray(z_grid, dtype=float)
    return {
        "name": name,
        "dimension": dimension,
        "resolution": resolution,
        "x_axis": axis.tolist(),
        "y_axis": axis.tolist(),
        "z_grid": values.tolist(),
        "plot_bounds": [float(plot_lower), float(plot_upper)],
        "minimum": float(np.min(values)),
        "maximum": float(np.max(values)),
        "fixed_coordinate": float(np.mean(base)),
        "fixed_coordinates_text": (
            "No remaining coordinates (D=2)."
            if dimension == 2
            else f"Coordinates x3…xD are fixed at the {reference_vector_source}. {plot_note}"
        ),
        "slice_definition": (
            f"x1 and x2 vary; all remaining coordinates are fixed at the {reference_vector_source}."
        ),
        "reference_vector_source": reference_vector_source,
        "reference_vector": base.tolist(),
    }


@app.post("/api/v1/benchmarks/{name}/evaluate")
def evaluate(name: str, req: EvalRequest, include_pysoa_classical: bool = False):
    registry = get_benchmark_registry(req.dimension, include_opfunu=True, include_pysoa_classical=include_pysoa_classical)
    if name not in registry:
        raise HTTPException(404, "Unknown benchmark")
    try:
        return {"benchmark": name, "fitness": registry[name].evaluate(req.x)}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


def _normalize_plugin_parameters(
    base_algorithm: str,
    values: dict[str, int | float | bool | str],
) -> dict[str, int | float | bool | str]:
    """Validate numeric overrides against a plugin's declared parameter schema."""
    registry = get_algorithm_registry()
    schema = list(registry.info(base_algorithm).parameters)
    if not schema and values:
        raise ValueError(f"algorithm {base_algorithm!r} does not expose a parameter schema")
    specs = {str(item["key"]): item for item in schema}
    unknown = sorted(set(values) - set(specs))
    if unknown:
        raise ValueError(f"unsupported parameters for {base_algorithm}: {', '.join(unknown)}")
    normalized: dict[str, int | float | bool | str] = {}
    for key, spec in specs.items():
        raw = values.get(key, spec.get("default"))
        if raw is None:
            if spec.get("required", True):
                raise ValueError(f"missing required parameter {key!r} for {base_algorithm}")
            continue
        kind = str(spec.get("type", "number"))
        if kind == "boolean":
            if not isinstance(raw, bool):
                raise ValueError(f"{key} must be a boolean")
            normalized[key] = raw
        elif kind == "string":
            if not isinstance(raw, str):
                raise ValueError(f"{key} must be a string")
            normalized[key] = raw
        elif kind == "select":
            if raw not in spec.get("options", []):
                raise ValueError(f"{key} must be one of the declared options")
            normalized[key] = raw
        else:
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise ValueError(f"{key} must be numeric")
            value = float(raw)
            if "min" in spec and value < float(spec["min"]):
                raise ValueError(f"{key} must be >= {spec['min']}")
            if "max" in spec and value > float(spec["max"]):
                raise ValueError(f"{key} must be <= {spec['max']}")
            if kind == "integer":
                if not value.is_integer():
                    raise ValueError(f"{key} must be an integer")
                normalized[key] = int(value)
            else:
                normalized[key] = value
    return normalized


def _validate_experiment_request(
    req: ExperimentRequest,
) -> dict[str, dict[str, object]]:
    if len(set(req.algorithms)) != len(req.algorithms):
        raise HTTPException(422, "algorithm selections must be unique")
    if len(set(req.benchmarks)) != len(req.benchmarks):
        raise HTTPException(422, "benchmark selections must be unique")
    try:
        normalize_dimensions(req.dimension, req.dimensions)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    algorithm_registry = get_algorithm_registry()
    profiles = {item["id"]: item for item in profile_store.list()}
    known_ids = set(algorithm_registry.names()) | set(profiles)
    unknown_algorithms = sorted(set(req.algorithms) - known_ids)
    if unknown_algorithms:
        raise HTTPException(422, f"unknown algorithms: {', '.join(unknown_algorithms)}")
    unknown_parameter_targets = sorted(set(req.algorithm_parameters) - set(req.algorithms))
    if unknown_parameter_targets:
        raise HTTPException(
            422,
            "algorithm_parameters contains unselected algorithms: "
            + ", ".join(unknown_parameter_targets),
        )

    configurations = profile_store.configurations(req.algorithms)
    for algorithm_id in req.algorithms:
        profile = configurations.get(algorithm_id)
        base_algorithm = str(profile["base_algorithm"]) if profile else algorithm_id
        overrides = dict(req.algorithm_parameters.get(algorithm_id, {}))
        if overrides:
            try:
                base_values = dict(profile.get("parameters", {})) if profile else {}
                if base_algorithm in ALGORITHM_CATALOG:
                    normalized = normalize_parameters(base_algorithm, {**base_values, **overrides})
                else:
                    normalized = _normalize_plugin_parameters(base_algorithm, {**base_values, **overrides})
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            info = algorithm_registry.info(base_algorithm)
            configurations[algorithm_id] = {
                "name": str(profile["name"]) if profile else info.display_name,
                "base_algorithm": base_algorithm,
                "parameters": normalized,
            }
        factory = algorithm_registry.factory(base_algorithm)
        minimum = int(getattr(factory, "minimum_population_size", 1))
        try:
            signature = inspect.signature(factory).parameters
        except (TypeError, ValueError):
            signature = {}
        if "population_size" in signature:
            effective_size = int(
                (configurations.get(algorithm_id) or {}).get("parameters", {}).get(
                    "population_size", req.population_size
                )
            )
            if effective_size < minimum:
                raise HTTPException(422, f"{base_algorithm} requires population_size >= {minimum}")
            if req.max_evals < minimum:
                raise HTTPException(422, f"{base_algorithm} requires max_evals >= {minimum}")
    return configurations


def _experiment_plan_for_request(
    req: ExperimentRequest,
    algorithm_configurations: dict[str, dict[str, object]],
) -> dict[str, Any]:
    try:
        return build_experiment_plan(
            algorithm_names=req.algorithms,
            benchmark_names=req.benchmarks,
            dimension=req.dimension,
            dimensions=req.dimensions,
            runs=req.runs,
            max_evals=req.max_evals,
            population_size=req.population_size,
            algorithm_configurations=algorithm_configurations,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc



def _research_study_directory(study_id: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{12}", study_id):
        raise HTTPException(422, "invalid research study identifier")
    destination = (ROOT / "results" / "research" / study_id).resolve()
    if not destination.is_relative_to((ROOT / "results" / "research").resolve()):
        raise HTTPException(400, "research study path is outside the results archive")
    return destination


def _run_saved_research_study(study_id: str, config: dict[str, Any], *, resume: bool):
    destination = _research_study_directory(study_id)
    destination.mkdir(parents=True, exist_ok=True)
    config_path = destination / "study_config.json"
    if not config_path.exists():
        config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        result = run_research_study(config, destination, resume=resume)
        manifest = write_manifest(
            destination,
            artifact_type="research_parameter_study",
            context={
                "study_id": study_id,
                "study_type": config["study_type"],
                "algorithm": config["algorithm"],
                "benchmark": config["benchmark"],
                "tasks": result["task_count"],
                "workers": config.get("workers", 1),
            },
        )
        return {
            "study_id": study_id,
            "status": "completed",
            "result": result,
            "artifact_manifest": manifest["artifact"],
        }
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/research/studies")
def create_research_study(req: ResearchStudyRequest):
    payload = req.model_dump(exclude={"study_id"}, exclude_none=True)
    study_id = req.study_id or uuid4().hex[:12]
    destination = _research_study_directory(study_id)
    if req.study_id and destination.exists():
        if not (destination / "study_config.json").is_file():
            raise HTTPException(404, "Research study checkpoint not found")
        saved = json.loads((destination / "study_config.json").read_text(encoding="utf-8"))
        if saved != payload:
            raise HTTPException(409, "Submitted configuration differs from the saved study; use the original configuration to resume")
        if (destination / "research_result.json").is_file():
            result = json.loads((destination / "research_result.json").read_text(encoding="utf-8"))
            manifest = verify_manifest(destination)
            return {"study_id": study_id, "status": "completed", "result": result,
                    "artifact_manifest": manifest.get("manifest", {}).get("artifact")}
        return _run_saved_research_study(study_id, saved, resume=True)
    if destination.exists():
        raise HTTPException(409, "Research study identifier already exists")
    return _run_saved_research_study(study_id, payload, resume=False)


@app.get("/api/v1/research/studies/{study_id}")
def get_research_study(study_id: str):
    destination = _research_study_directory(study_id)
    if not destination.is_dir():
        raise HTTPException(404, "Research study not found")
    result_path = destination / "research_result.json"
    checkpoint_path = destination / "checkpoint.json"
    if result_path.is_file():
        return {
            "study_id": study_id,
            "status": "completed",
            "result": json.loads(result_path.read_text(encoding="utf-8")),
            "integrity": verify_manifest(destination),
        }
    if checkpoint_path.is_file():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        return {
            "study_id": study_id,
            "status": checkpoint.get("status", "running"),
            "completed_tasks": checkpoint.get("completed_count", len(checkpoint.get("completed_tasks", []))),
            "total_tasks": checkpoint.get("total_tasks"),
            "updated_at_utc": checkpoint.get("updated_at_utc"),
        }
    raise HTTPException(404, "Research study checkpoint not found")


@app.post("/api/v1/research/studies/{study_id}/resume")
def resume_research_study(study_id: str):
    destination = _research_study_directory(study_id)
    config_path = destination / "study_config.json"
    if not config_path.is_file():
        raise HTTPException(404, "Research study configuration not found")
    if (destination / "research_result.json").is_file():
        raise HTTPException(409, "Research study is already complete")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    return _run_saved_research_study(study_id, config, resume=True)


def _engineering_problem(problem_id: str):
    registry = get_engineering_registry()
    try:
        return registry.get(problem_id)
    except KeyError:
        custom = load_custom_problems(ROOT / "configs" / "custom_engineering_problems.json")
        for problem in custom:
            if problem.id == problem_id:
                return problem
    raise HTTPException(404, f"Unknown engineering problem: {problem_id}")


def _save_engineering_artifact(result: dict[str, Any], artifact_kind: str) -> dict[str, Any]:
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(result.get("problem_id", "engineering")))
    artifact_id = uuid4().hex[:12]
    destination = ROOT / "results" / "engineering" / f"{safe_name}_{artifact_id}"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "engineering_result.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    manifest = write_manifest(
        destination,
        artifact_type=artifact_kind,
        context={
            "problem_id": result.get("problem_id"),
            "algorithm": result.get("algorithm"),
            "seed": result.get("seed"),
            "nfe": result.get("nfe"),
        },
    )
    result["artifact_id"] = artifact_id
    result["artifact_manifest"] = manifest
    result["artifact_relative_path"] = str(destination.relative_to(ROOT))
    return result


@app.get("/api/v1/engineering/problems")
def engineering_problems(
    q: str | None = None,
    tag: list[str] = Query(default=[]),
    tag_match: Literal["any", "all"] = "any",
    category: str | None = None,
):
    try:
        return filter_records(
            _engineering_api_records(),
            query=q,
            tags=tag,
            tag_match=tag_match,
            category=category,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/engineering/problems/{problem_id}")
def engineering_problem_detail(problem_id: str):
    problem = _engineering_problem(problem_id)
    registry = get_engineering_registry()
    try:
        source = registry.source_for(problem.id)
    except KeyError:
        source = "custom"
    return problem.metadata(source=source)


@app.get("/api/v1/engineering/plugins")
def engineering_plugins():
    registry = get_engineering_registry()
    return {
        "plugins": registry.plugin_diagnostics,
        "entry_point_group": "morp.engineering",
    }


@app.post("/api/v1/engineering/solve")
def engineering_solve(req: EngineeringSolveRequest):
    problem = _engineering_problem(req.problem_id)
    try:
        result = solve_engineering_problem(
            problem,
            algorithm_name=req.algorithm,
            seed=req.seed,
            max_evals=req.max_evals,
            population_size=req.population_size,
            penalty_method=req.penalty_method,
            penalty_factor=req.penalty_factor,
        )
        return _save_engineering_artifact(result, "engineering_single_objective_design")
    except (ValueError, KeyError, ArithmeticError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/engineering/multiobjective/run")
@app.post("/api/v1/optimization/multiobjective/run")
def engineering_multiobjective(req: EngineeringNSGA2Request):
    problem = _engineering_problem(req.problem_id)
    try:
        result = run_nsga2(
            problem,
            seed=req.seed,
            max_evals=req.max_evals,
            population_size=req.population_size,
            crossover_probability=req.crossover_probability,
            mutation_probability=req.mutation_probability,
        )
        if req.reference_point is not None:
            objective_names = list(result["pareto_front"][0]["objectives"])
            if len(req.reference_point) != len(objective_names):
                raise ValueError(
                    "reference_point must contain "
                    f"{len(objective_names)} values in objective order {objective_names}"
                )
            objective_points = [
                [item["objectives"][name] for name in objective_names]
                for item in result["pareto_front"]
            ]
            result["quality_indicators"] = evaluate_pareto_quality(
                objective_points, reference_point=req.reference_point, seed=req.seed
            )
            result["quality_indicators"]["objective_order"] = objective_names
        return _save_engineering_artifact(result, "engineering_multiobjective_pareto_search")
    except (ValueError, KeyError, ArithmeticError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/optimization/multiobjective/metrics")
def multiobjective_metrics(req: MultiObjectiveMetricsRequest):
    try:
        return evaluate_pareto_quality(
            req.approximation,
            reference_point=req.reference_point,
            reference_front=req.reference_front,
            seed=req.seed,
            samples=req.samples,
        )
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/engineering/custom-problems")
def engineering_custom_problems():
    return [problem.metadata() for problem in load_custom_problems(
        ROOT / "configs" / "custom_engineering_problems.json"
    )]


@app.post("/api/v1/engineering/custom-problems", status_code=201)
def create_engineering_custom_problem(req: CustomEngineeringProblemRequest):
    try:
        problem = save_custom_definition(
            ROOT / "configs" / "custom_engineering_problems.json", req.problem
        )
        return problem.metadata()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

def _validated_preset_payload(payload: ExperimentPresetRequest) -> dict[str, Any]:
    """Validate stored configuration against the same live contract as execution."""
    try:
        req = ExperimentRequest.model_validate(payload.config)
    except ValidationError as exc:
        raise HTTPException(422, f"Invalid experiment configuration: {exc}") from exc
    algorithm_configurations = _validate_experiment_request(req)
    plan = _experiment_plan_for_request(req, algorithm_configurations)
    if not plan["is_valid"]:
        raise HTTPException(
            422,
            {"message": "workflow configuration contains incompatible matrix cells", "plan": plan},
        )
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    return req.model_dump()


@app.get("/api/v1/experiments/presets")
def list_experiment_presets():
    """List saved, versioned experiment workflow configurations."""
    try:
        return preset_store.list()
    except ValueError as exc:
        raise HTTPException(500, str(exc)) from exc


@app.post("/api/v1/experiments/presets", status_code=201)
def create_experiment_preset(payload: ExperimentPresetRequest):
    config = _validated_preset_payload(payload)
    try:
        return preset_store.create(
            name=payload.name, description=payload.description,
            tags=payload.tags, config=config,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/experiments/presets/{preset_id}")
def get_experiment_preset(preset_id: str):
    try:
        record = preset_store.get(preset_id)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if record is None:
        raise HTTPException(404, "Experiment workflow not found")
    return record


@app.put("/api/v1/experiments/presets/{preset_id}")
def update_experiment_preset(preset_id: str, payload: ExperimentPresetRequest):
    config = _validated_preset_payload(payload)
    try:
        record = preset_store.update(
            preset_id, name=payload.name, description=payload.description,
            tags=payload.tags, config=config,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if record is None:
        raise HTTPException(404, "Experiment workflow not found")
    return record


@app.delete("/api/v1/experiments/presets/{preset_id}", status_code=204)
def delete_experiment_preset(preset_id: str):
    try:
        deleted = preset_store.delete(preset_id)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if not deleted:
        raise HTTPException(404, "Experiment workflow not found")
    return None


@app.post("/api/v1/experiments/plan")
def plan_experiment(req: ExperimentRequest):
    """Validate and preview the complete algorithm × benchmark × dimension matrix."""
    algorithm_configurations = _validate_experiment_request(req)
    return _experiment_plan_for_request(req, algorithm_configurations)


@app.post("/api/v1/experiments/run")
def run_experiment(req: ExperimentRequest):
    algorithm_configurations = _validate_experiment_request(req)
    plan = _experiment_plan_for_request(req, algorithm_configurations)
    if not plan["is_valid"]:
        raise HTTPException(422, {"message": "experiment matrix contains incompatible cells", "plan": plan})
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    destination = ROOT / "results" / req.experiment_name
    try:
        return run_experiment_suite(
            algorithm_names=req.algorithms,
            benchmark_names=req.benchmarks,
            dimension=req.dimensions or req.dimension,
            runs=req.runs,
            max_evals=req.max_evals,
            population_size=req.population_size,
            base_seed=req.seed,
            output_dir=destination,
            success_tolerance=req.success_tolerance,
            algorithm_configurations=algorithm_configurations,
            workers=req.workers,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/experiments/ablation", status_code=202)
def create_pso_ablation_job(req: AblationRequest):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    if len(set(req.benchmarks)) != len(req.benchmarks):
        raise HTTPException(422, "benchmark selections must be unique")
    if req.inertia_end > req.inertia_start:
        raise HTTPException(422, "inertia_end must be <= inertia_start")

    known_benchmarks = set(get_benchmark_registry(req.dimension, include_opfunu=True, include_pysoa_classical=True))
    unknown = sorted(set(req.benchmarks) - known_benchmarks)
    if unknown:
        raise HTTPException(422, f"unknown benchmarks: {', '.join(unknown)}")

    if req.profile_id:
        selected = profile_store.configurations([req.profile_id]).get(req.profile_id)
        if selected is None or selected["base_algorithm"] != "PSO":
            raise HTTPException(422, "profile_id must identify an existing PSO parameter profile")
        base_parameters = dict(selected["parameters"])
        source_profile_name = str(selected["name"])
    else:
        try:
            base_parameters = normalize_parameters("PSO", {
                "population_size": req.population_size,
                "inertia_start": req.inertia_start,
                "inertia_end": req.inertia_end,
                "cognitive": req.cognitive,
                "social": req.social,
            })
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        source_profile_name = "Built-in PSO defaults / request parameters"

    if req.max_evals <= int(base_parameters["population_size"]):
        raise HTTPException(
            422,
            "max_evals must exceed the effective population size so the study includes an update step",
        )

    variants = [
        {
            "id": "pso_ablation_baseline",
            "name": "PSO — Baseline",
            "removed_components": [],
            "overrides": {},
        },
        {
            "id": "pso_ablation_no_inertia",
            "name": "PSO — No inertia",
            "removed_components": ["inertia / velocity-memory term"],
            "overrides": {"inertia_start": 0.0, "inertia_end": 0.0},
        },
        {
            "id": "pso_ablation_no_cognitive",
            "name": "PSO — No cognitive term",
            "removed_components": ["personal-best attraction"],
            "overrides": {"cognitive": 0.0},
        },
        {
            "id": "pso_ablation_no_social",
            "name": "PSO — No social term",
            "removed_components": ["global-best attraction"],
            "overrides": {"social": 0.0},
        },
    ]
    algorithm_configurations = {}
    algorithm_ids = []
    for variant in variants:
        algorithm_id = variant["id"]
        parameters = {**base_parameters, **variant["overrides"]}
        algorithm_ids.append(algorithm_id)
        algorithm_configurations[algorithm_id] = {
            "name": variant["name"],
            "base_algorithm": "PSO",
            "parameters": parameters,
        }

    design = {
        "study_type": "pso_component_ablation",
        "title": "PSO component ablation study",
        "base_algorithm": "Global-best PSO",
        "source_profile_id": req.profile_id,
        "source_profile_name": source_profile_name,
        "base_parameters": base_parameters,
        "variants": variants,
        "controlled_protocol": {
            "dimension": req.dimension,
            "runs": req.runs,
            "max_evals": req.max_evals,
            "population_size": base_parameters["population_size"],
            "base_seed": req.seed,
            "same_seed_sequence_for_every_variant_and_benchmark": True,
            "one_component_removed_per_variant": True,
        },
        "interpretation": (
            "Each ablation variant disables one named PSO component while keeping the other "
            "base parameters unchanged. Results estimate component contribution under this "
            "specific implementation and protocol; they do not establish universal causality."
        ),
    }
    config = {
        "experiment_name": req.experiment_name,
        "algorithms": algorithm_ids,
        "benchmarks": req.benchmarks,
        "dimension": req.dimension,
        "runs": req.runs,
        "max_evals": req.max_evals,
        "population_size": int(base_parameters["population_size"]),
        "seed": req.seed,
        "success_tolerance": req.success_tolerance,
        "algorithm_configurations": algorithm_configurations,
        "experiment_metadata": design,
        "study_type": "pso_component_ablation",
        "workers": req.workers,
    }
    try:
        return job_manager.start(config)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/experiments/jobs", status_code=202)
def create_experiment_job(req: ExperimentRequest):
    algorithm_configurations = _validate_experiment_request(req)
    plan = _experiment_plan_for_request(req, algorithm_configurations)
    if not plan["is_valid"]:
        raise HTTPException(422, {"message": "experiment matrix contains incompatible cells", "plan": plan})
    if not re.fullmatch(r"[A-Za-z0-9_-]+", req.experiment_name):
        raise HTTPException(422, "experiment_name may contain only letters, numbers, '_' and '-'")
    try:
        config = req.model_dump()
        config["algorithm_configurations"] = algorithm_configurations
        return job_manager.start(config)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/experiments/jobs")
def list_experiment_jobs(limit: int = 20):
    if not 1 <= limit <= 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    return job_manager.list(limit)


@app.get("/api/v1/experiments/jobs/{job_id}")
def get_experiment_job(job_id: str):
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    return state


@app.get("/api/v1/analytics/jobs/{job_id}")
def get_experiment_analytics(job_id: str):
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    if state.get("status") != "completed":
        raise HTTPException(409, "Analytics are available after the experiment completes")
    output_dir = Path(state["output_dir"]).resolve()
    if not output_dir.is_relative_to(job_manager.results_root.resolve()):
        raise HTTPException(400, "Experiment output path is outside the results archive")
    try:
        return analyze_experiment_directory(output_dir)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/experiments/jobs/{job_id}/files/{filename}")
def download_experiment_file(job_id: str, filename: str):
    path = job_manager.file_path(job_id, filename)
    if path is None:
        raise HTTPException(404, "Experiment output file not found or job is not complete")
    return FileResponse(path, filename=filename)



@app.post("/api/v1/operations/preflight")
def research_preflight(req: ExperimentRequest):
    configurations = _validate_experiment_request(req)
    plan = _experiment_plan_for_request(req, configurations)
    return research_ops.preflight(req.model_dump(), plan)


@app.post("/api/v1/operations/queue")
def enqueue_experiment(req: ExperimentRequest):
    configurations = _validate_experiment_request(req)
    plan = _experiment_plan_for_request(req, configurations)
    result = research_ops.preflight(req.model_dump(), plan)
    if not result["can_launch"]:
        raise HTTPException(422, {"message": "Scientific preflight blocked this experiment", "preflight": result})
    config = req.model_dump()
    config["algorithm_configurations"] = configurations
    return research_ops.enqueue(config)


@app.get("/api/v1/operations/queue")
def get_experiment_queue():
    return research_ops.queue_status()


@app.post("/api/v1/operations/queue/{queue_id}/cancel")
def cancel_queued_experiment(queue_id: str):
    try:
        return research_ops.cancel_queue_item(queue_id)
    except KeyError as exc:
        raise HTTPException(404, "Queue item not found") from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.post("/api/v1/operations/queue/{queue_id}/restart")
def restart_interrupted_experiment(queue_id: str):
    try:
        return research_ops.restart_interrupted(queue_id)
    except KeyError as exc:
        raise HTTPException(404, "Queue item not found") from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.get("/api/v1/operations/notifications")
def get_operation_notifications(limit: int = Query(default=100, ge=1, le=500)):
    return research_ops.notifications(limit)


@app.get("/api/v1/operations/resources")
def get_resource_telemetry():
    return research_ops.resource_monitor()


@app.get("/api/v1/operations/algorithm-validation")
def get_algorithm_validation_inventory():
    return research_ops.validation_inventory()


@app.get("/api/v1/operations/jobs/{job_id}/reproducibility")
def download_reproducibility_package(job_id: str):
    try:
        package = research_ops.reproducibility_zip(job_id)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return FileResponse(package, filename=package.name, media_type="application/zip")


@app.get("/api/v1/operations/jobs/{job_id}/convergence")
def get_advanced_convergence(job_id: str):
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    if state.get("status") != "completed":
        raise HTTPException(409, "Convergence analysis is available after completion")
    output_dir = Path(state["output_dir"]).resolve()
    if not output_dir.is_relative_to(job_manager.results_root.resolve()):
        raise HTTPException(400, "Experiment output path is outside results")
    try:
        result = analyze_experiment_directory(output_dir)
        result["analysis_contract"] = {
            "available": ["best", "mean", "median", "quartiles", "diversity_when_recorded"],
            "note": "Diversity is only reported when the run output records it; it is not reconstructed from fitness values."
        }
        return result
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/reports/jobs")
def list_report_jobs(limit: int = Query(default=50, ge=1, le=100)):
    """List completed experiment jobs and their available ProofMark report status."""
    rows = []
    for state in job_manager.list(limit):
        if state.get("status") != "completed":
            continue
        job_id = str(state.get("job_id", ""))
        if not re.fullmatch(r"[A-Fa-f0-9]{12}", job_id):
            continue
        report_dir = ROOT / "results_reports" / job_id
        proof_path = report_dir / "report.proof.json"
        report_available = proof_path.is_file()
        report_id = None
        pdf_sha256 = None
        integrity_valid = None
        if report_available:
            try:
                proof = json.loads(proof_path.read_text(encoding="utf-8"))
                report_id = proof.get("report_id")
                pdf_sha256 = proof.get("report", {}).get("pdf_sha256")
                integrity_valid = verify_research_report(report_dir).get("integrity_valid")
            except (OSError, json.JSONDecodeError):
                integrity_valid = False
        rows.append({
            "job": state,
            "report_available": report_available,
            "report_id": report_id,
            "pdf_sha256": pdf_sha256,
            "integrity_valid": integrity_valid,
        })
    return rows


@app.post("/api/v1/reports/jobs/{job_id}/generate")
def generate_job_research_report(job_id: str):
    """Generate a ProofMark PDF package from a completed, integrity-checked experiment."""
    if not re.fullmatch(r"[A-Fa-f0-9]{12}", job_id):
        raise HTTPException(422, "invalid experiment job identifier")
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    if state.get("status") != "completed":
        raise HTTPException(409, "A research report can only be generated after completion")
    experiment_dir = Path(state["output_dir"]).resolve()
    if not experiment_dir.is_relative_to(job_manager.results_root.resolve()):
        raise HTTPException(400, "Experiment output path is outside the results archive")
    report_dir = ROOT / "results_reports" / job_id
    try:
        return generate_research_report(
            experiment_dir,
            report_dir,
            project_root=ROOT,
        )
    except (ValueError, OSError, json.JSONDecodeError, RuntimeError) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/reports/jobs/{job_id}/verify")
def verify_job_research_report(job_id: str):
    if not re.fullmatch(r"[A-Fa-f0-9]{12}", job_id):
        raise HTTPException(422, "invalid experiment job identifier")
    state = job_manager.get(job_id)
    if state is None:
        raise HTTPException(404, "Experiment job not found")
    report_dir = ROOT / "results_reports" / job_id
    result = verify_research_report(report_dir)
    if result.get("status") == "proof_missing":
        raise HTTPException(404, "Research report has not been generated")
    return result


@app.get("/api/v1/reports/jobs/{job_id}/files/{filename}")
def download_job_research_report_file(job_id: str, filename: str):
    if not re.fullmatch(r"[A-Fa-f0-9]{12}", job_id):
        raise HTTPException(422, "invalid experiment job identifier")
    if filename not in {
        "report.pdf",
        "report.proof.json",
        "report.qr.png",
        "provenance.json",
        "provenance.sig.json",
    }:
        raise HTTPException(404, "Report file not found")
    state = job_manager.get(job_id)
    if state is None or state.get("status") != "completed":
        raise HTTPException(404, "Completed experiment not found")
    path = (ROOT / "results_reports" / job_id / filename).resolve()
    if not path.is_relative_to((ROOT / "results_reports").resolve()) or not path.is_file():
        raise HTTPException(404, "Report file not found")
    media_type = "application/pdf" if filename.endswith(".pdf") else None
    return FileResponse(path, filename=filename, media_type=media_type)


@app.post("/api/v1/statistics/wilcoxon")
def stats_wilcoxon(req: PairRequest):
    try:
        return wilcoxon_paired(req.a, req.b)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/statistics/friedman")
def stats_friedman(req: FriedmanRequest):
    try:
        return friedman_test(*req.samples)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/api/v1/statistics/holm")
def stats_holm(req: PValuesRequest):
    try:
        adjusted = holm_adjust(req.p_values)
        return {"raw_p_values": req.p_values, "adjusted_p_values": adjusted, "method": "Holm"}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/v1/engineering/catalog")
def engineering_catalog():
    return json.loads(
        (ROOT / "src/metaheuristic_lab/engineering/catalog.json").read_text(encoding="utf-8")
    )
