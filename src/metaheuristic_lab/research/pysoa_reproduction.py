# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-PYSOA-REPRODUCTION-0160

"""Chunked, resumable execution of the PySOA article's benchmark protocol.

The full paper matrix is intentionally split into small independent chunks so
MORP's per-job safety limits are respected. CEC provider functions remain an
external dependency and are never copied into the MORP release archive.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import inspect
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from metaheuristic_lab import __version__
from metaheuristic_lab.algorithms.registry import get_algorithm_registry
from metaheuristic_lab.benchmarks.opfunu_provider import cec_provider_info
from metaheuristic_lab.benchmarks.pysoa_cec import (
    CEC2017_PYSOA_DIMENSIONS,
    CEC2017_PYSOA_FUNCTION_IDS,
    CEC2019_OFFICIAL_DIMENSIONS,
    load_pysoa_cec2017,
    load_pysoa_cec2019_official,
)
from metaheuristic_lab.benchmarks.pysoa_classical import pysoa_classical_benchmarks
from metaheuristic_lab.experiments.batch import run_experiment_suite
from metaheuristic_lab.provenance import read_project_metadata, write_manifest
from metaheuristic_lab.statistics.analytics import analyze_experiment_directory

PYSOA_ARTICLE_DOI = "10.1007/s10586-026-05958-5"
PYSOA_PAPER_ALGORITHM_IDS = (
    "GWO", "WOA", "SO", "GFA", "HSO", "BPBO", "COVIDOA", "DMOA",
    "TS", "KLA", "HO", "MSA", "POA", "xSCMA-ES", "PySOA",
)
PYSOA_COMPARATOR_IDS = PYSOA_PAPER_ALGORITHM_IDS[:-1]
DEFAULT_POPULATION_SIZE = 30
DEFAULT_RUNS = 30
DEFAULT_NFE = 15_000
DEFAULT_CONVERGENCE_SAMPLES = 41
DEFAULT_CHUNK_SIZE = 3

PAPER_PARAMETER_PRESETS = {
    "GWO": {},
    "WOA": {"spiral_constant": 1.0, "a2_start": -1.0, "a2_end": -2.0},
    "SO": {"male_ratio": 0.5},
    "BPBO": {"finding_probability": 0.7},
    "HSO": {
        "alpha": 3.0, "initial_temperature": 10000.0, "cooling_rate": 0.995,
        "initial_mutation_rate": 0.5, "final_mutation_rate": 0.1,
        "initial_mutation_step": 0.3, "final_mutation_step": 0.1,
    },
    "GFA": {"sparks_per_firework": 50},
    "COVIDOA": {"mutation_rate": 0.1, "number_of_proteins": 2, "shifting_number": 1},
    "DMOA": {"babysitters": 3},
    "TS": {"main_stars": 3, "signal_to_noise": 10, "gravitational_constant": 0.1},
    "KLA": {},
    "HO": {"levy_beta": 1.5, "temperature_schedule": "linear"},
    "MSA": {
        "archive_length": 1.0, "exploration_probability": 0.5,
        "sexual_cannibalism_probability": 0.2, "gravity_rate": 6.0,
        "strike_failure": 0.5, "recycling_schedule": "linear",
    },
    "POA": {"exploitation_start": 0.2, "exploitation_end": 0.0},
    "xSCMA-ES": {"parents": 15, "initial_sigma_fraction": 0.3},
    "PySOA": {"max_distance": 100.0},
}

TABLE4_PARAMETER_NOTES = {
    "GWO": "a decreases linearly 2->0 in the implementation.",
    "WOA": "a1=2->0, a2=-1->-2, b=1 are explicitly configured.",
    "SO": "Q/Temp/E are internal dynamic terms; male_ratio=0.5 is selected within the article's [0.3,0.7] interval.",
    "BPBO": "Pi=0.7 explicitly configured.",
    "HSO": "All Table 4 scalar settings explicitly configured.",
    "GFA": "Table 4 lists m=50, Smin=5, Smax=50, Amax(bound-dependent), Amin=e^-4. Only the exposed spark-count parameter is set to 50; the current GFA implementation follows the cited 2024 Gyro Fireworks paper and does not implement the complete Table 4 spark-amplitude model. This comparator is provisional.",
    "COVIDOA": "MR=0.1, Np=2, Shn=1 explicitly configured.",
    "DMOA": "Nb=3 explicitly configured; Nalpha is the remaining population. The peep factor is not specified in Table 4 and remains an implementation default.",
    "TS": "ns=3, SN=10, G=0.1 explicitly configured.",
    "KLA": "Table 4 parameters are dynamic ratios derived during execution; no fixed scalar preset is listed.",
    "HO": "Tp=1->0 is now selectable and the runner uses the linear Table 4 schedule; alpha and Levy samples remain internal random terms.",
    "MSA": "A=1, p=0.5, Pc=0.2, rho=6, Pf=0.5->0 and F=0->1 are configured; Vs is sampled internally. The runner uses linear F per Table 4.",
    "POA": "Exploration I is sampled from {1,2}; exploitation coefficient decreases 0.2->0.",
    "xSCMA-ES": "mu=15 for N=30; sigma0=0.3*mean(ub-lb) is an explicit assumption because Table 4 only says bound-dependent. The equation implementation remains provisional.",
    "PySOA": "Uniform-random initial population is retained. Dynamic rho/IR/S/H/Temp are algorithm internals; max_distance=100 follows the public MATLAB main defaults.",
}

ALGORITHM_VALIDATION_NOTES = {
    "HSO": "Paper-derived implementation; author MATLAB trace parity pending.",
    "BPBO": "Paper-derived implementation; author MATLAB trace parity pending.",
    "GFA": "The PySOA Table 4 parameter description differs from the cited GFA paper; implementation follows the GFA paper.",
    "KLA": "Paper-derived interpretation; ambiguous OCR equations require author-source parity.",
    "xSCMA-ES": "Maps the paper's inconsistent CMA-SE/CMS-ES/CMA-ES label to cited reference [9]; implementation remains provisional pending full equation and author-code parity.",
    "COVIDOA": "Paper-derived implementation; protein recombination interpretation requires author MATLAB parity.",
    "DMOA": "Paper-derived implementation; the peep parameter is not explicit in PySOA Table 4.",
    "TS": "Paper-derived implementation; parity with author MATLAB code pending.",
    "HO": "PySOA Table 4 describes linear temperature decay; the original HO source uses a different schedule.",
    "MSA": "Paper-derived implementation; original MSA schedule differs from the PySOA Table 4 description.",
    "POA": "Implementation follows the PySOA Table 4 decreasing coefficient; the original POA paper uses a constant coefficient.",
    "GWO": "Existing MORP implementation; exact author experiment trace parity not established.",
    "WOA": "Existing MORP implementation; exact author experiment trace parity not established.",
    "SO": "Paper-derived implementation; author MATLAB trace parity pending.",
    "PySOA": "Focal algorithm implementation; original paper's exact random-stream and initialization trace parity remains to be verified.",
}


def _algorithm_configurations(population_size: int) -> dict[str, dict[str, Any]]:
    registry = get_algorithm_registry()
    missing = sorted(set(PYSOA_PAPER_ALGORITHM_IDS) - set(registry.names()))
    if missing:
        raise RuntimeError(f"Missing PySOA paper algorithms in MORP registry: {missing}")

    configurations: dict[str, dict[str, Any]] = {}
    for algorithm_id in PYSOA_PAPER_ALGORITHM_IDS:
        factory = registry.factory(algorithm_id)
        signature = inspect.signature(factory)
        parameters: dict[str, Any] = {}
        for name, parameter in signature.parameters.items():
            if name == "population_size":
                parameters[name] = int(population_size)
            elif name in PAPER_PARAMETER_PRESETS.get(algorithm_id, {}):
                parameters[name] = PAPER_PARAMETER_PRESETS[algorithm_id][name]
            elif parameter.default is not inspect.Parameter.empty:
                parameters[name] = parameter.default
            else:
                raise RuntimeError(
                    f"Algorithm {algorithm_id} has a required parameter without a paper preset: {name}"
                )
        configurations[algorithm_id] = {
            "name": algorithm_id,
            "base_algorithm": algorithm_id,
            "parameters": parameters,
            "table4_parameter_note": TABLE4_PARAMETER_NOTES.get(algorithm_id, ""),
        }
    return configurations


def _chunks(values: list[str], size: int) -> Iterable[list[str]]:
    for index in range(0, len(values), size):
        yield values[index:index + size]


def build_reproduction_plan(
    suite: str = "all", *, chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> dict[str, Any]:
    if suite not in {"classical", "cec2017", "cec2019", "all"}:
        raise ValueError("suite must be classical, cec2017, cec2019 or all")
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")

    chunks: list[dict[str, Any]] = []
    dimensions: set[int] = set()

    if suite in {"classical", "all"}:
        classical_names = list(pysoa_classical_benchmarks().keys())
        for group_index, names in enumerate(_chunks(classical_names, chunk_size), start=1):
            chunks.append({
                "id": f"classical-d30-{group_index:02d}",
                "suite": "classical",
                "dimension": 30,
                "benchmarks": names,
            })
        dimensions.update({30, 2, 3, 4, 6})

    if suite in {"cec2017", "all"}:
        expected_names = [f"CEC2017-F{fid:02d}" for fid in CEC2017_PYSOA_FUNCTION_IDS]
        for dimension in CEC2017_PYSOA_DIMENSIONS:
            for group_index, names in enumerate(_chunks(expected_names, chunk_size), start=1):
                chunks.append({
                    "id": f"cec2017-d{dimension}-{group_index:02d}",
                    "suite": "cec2017",
                    "dimension": dimension,
                    "benchmarks": names,
                })
            dimensions.add(dimension)

    if suite in {"cec2019", "all"}:
        names = [f"CEC2019-F{fid:02d}" for fid in CEC2019_OFFICIAL_DIMENSIONS]
        for group_index, group in enumerate(_chunks(names, chunk_size), start=1):
            # All official 100-Digit functions are marked fixed-dimension by the
            # loader; D=10 is only the registry discovery dimension here.
            chunks.append({
                "id": f"cec2019-official-{group_index:02d}",
                "suite": "cec2019_official",
                "dimension": 10,
                "benchmarks": group,
            })
        dimensions.update(CEC2019_OFFICIAL_DIMENSIONS.values())

    expected_cells = sum(len(item["benchmarks"]) for item in chunks)
    return {
        "schema_version": "1.0",
        "suite_selection": suite,
        "article_doi": PYSOA_ARTICLE_DOI,
        "algorithm_ids": list(PYSOA_PAPER_ALGORITHM_IDS),
        "comparator_count": len(PYSOA_COMPARATOR_IDS),
        "focal_algorithm": "PySOA",
        "expected_benchmark_cells": expected_cells,
        "expected_dimensions": sorted(dimensions),
        "chunks": chunks,
        "protocol": {
            "population_size": DEFAULT_POPULATION_SIZE,
            "independent_runs": DEFAULT_RUNS,
            "max_objective_evaluations_per_run": DEFAULT_NFE,
            "seed_policy": "paired seed sequence: base_seed + run_index reused across algorithms within each benchmark",
            "cec2017_dimensions": list(CEC2017_PYSOA_DIMENSIONS),
            "cec2017_function_count_per_dimension": 29,
            "cec2019_protocol": "official-100-digit per-function dimensions and bounds",
            "cec2019_dimensions": {str(k): v for k, v in CEC2019_OFFICIAL_DIMENSIONS.items()},
        },
    }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _sample_convergence(
    rows: list[dict[str, str]], *, max_evals: int, sample_count: int,
) -> list[dict[str, str]]:
    grouped: dict[tuple[str, str, str, str, str], list[dict[str, str]]] = {}
    for row in rows:
        key = (
            row.get("algorithm_id", ""), row.get("function", ""), row.get("dimension", ""),
            row.get("run", ""), row.get("seed", ""),
        )
        grouped.setdefault(key, []).append(row)

    targets = np.unique(np.rint(np.linspace(1, max_evals, sample_count)).astype(int))
    sampled: list[dict[str, str]] = []
    for key in sorted(grouped):
        trace = sorted(grouped[key], key=lambda item: int(float(item["nfe"])))
        nfe = np.asarray([int(float(item["nfe"])) for item in trace], dtype=int)
        selected_indices: set[int] = set()
        for target in targets:
            index = int(np.searchsorted(nfe, target, side="right") - 1)
            selected_indices.add(max(0, min(index, len(trace) - 1)))
        sampled.extend(trace[index] for index in sorted(selected_indices))
    return sampled


def _part_is_complete(part_dir: Path, plan_hash: str) -> bool:
    manifest_path = part_dir / "chunk_manifest.json"
    runs_path = part_dir / "runs.csv"
    convergence_path = part_dir / "convergence.csv"
    if not (manifest_path.is_file() and runs_path.is_file() and convergence_path.is_file()):
        return False
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        return (
            manifest.get("status") == "completed"
            and manifest.get("plan_sha256") == plan_hash
            and manifest.get("runs_sha256") == _sha256(runs_path)
            and manifest.get("convergence_sha256") == _sha256(convergence_path)
        )
    except (OSError, ValueError, json.JSONDecodeError):
        return False


def _validate_provider_for_plan(plan: dict[str, Any]) -> dict[str, Any]:
    requested = {item["suite"] for item in plan["chunks"]}
    provider = cec_provider_info()
    if requested & {"cec2017", "cec2019_official"} and not provider["available"]:
        raise RuntimeError(
            "CEC provider is not installed. Start MORP with its one-click launcher and accept "
            "the OPFUNU-core installation prompt; then rerun this research command."
        )

    if "cec2017" in requested:
        for dimension in CEC2017_PYSOA_DIMENSIONS:
            functions, audit = load_pysoa_cec2017(dimension)
            if audit["status"] != "available" or len(functions) != 29:
                raise RuntimeError(
                    f"CEC 2017 D={dimension} preflight failed: "
                    f"{audit['status']} ({len(functions)}/29 functions)."
                )
    if "cec2019_official" in requested:
        functions, audit = load_pysoa_cec2019_official()
        if audit["status"] != "available" or len(functions) != 10:
            raise RuntimeError(
                f"CEC 2019 official preflight failed: {audit['status']} "
                f"({len(functions)}/10 functions)."
            )
    return provider


def run_pysoa_reproduction(
    *,
    suite: str = "all",
    runs: int = DEFAULT_RUNS,
    max_evals: int = DEFAULT_NFE,
    population_size: int = DEFAULT_POPULATION_SIZE,
    base_seed: int = 2026,
    workers: int = 1,
    output_dir: str | Path | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    convergence_samples: int = DEFAULT_CONVERGENCE_SAMPLES,
    force: bool = False,
    require_provider: bool = True,
) -> dict[str, Any]:
    if runs < 2:
        raise ValueError("Research reproduction requires at least two independent runs.")
    if max_evals < population_size:
        raise ValueError("max_evals must be at least population_size.")
    if population_size < 2:
        raise ValueError("population_size must be >= 2")
    if not 1 <= workers <= 16:
        raise ValueError("workers must be between 1 and 16")
    if convergence_samples < 2:
        raise ValueError("convergence_samples must be >= 2")

    plan = build_reproduction_plan(suite, chunk_size=chunk_size)
    algorithm_configurations = _algorithm_configurations(population_size)
    provider = _validate_provider_for_plan(plan) if require_provider else cec_provider_info()
    plan_hash_payload = {
        "plan": plan,
        "runs": runs,
        "max_evals": max_evals,
        "population_size": population_size,
        "base_seed": base_seed,
        "algorithm_configurations": algorithm_configurations,
    }
    plan_hash = hashlib.sha256(
        json.dumps(plan_hash_payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()

    if output_dir is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output = Path.cwd() / "results" / f"PySOA-reproduction-{suite}-{stamp}"
    else:
        output = Path(output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    parts_root = output / "parts"
    parts_root.mkdir(parents=True, exist_ok=True)

    if force:
        for part in parts_root.iterdir():
            if part.is_dir():
                shutil.rmtree(part)
            else:
                part.unlink()

    completed_chunks = 0
    for index, chunk in enumerate(plan["chunks"], start=1):
        part_dir = parts_root / chunk["id"]
        if _part_is_complete(part_dir, plan_hash):
            completed_chunks += 1
            print(f"[{index}/{len(plan['chunks'])}] {chunk['id']}: already complete; skipping.")
            continue
        if part_dir.exists():
            shutil.rmtree(part_dir)
        part_dir.mkdir(parents=True, exist_ok=True)
        work_dir = output / ".work" / chunk["id"]
        if work_dir.exists():
            shutil.rmtree(work_dir)
        work_dir.parent.mkdir(parents=True, exist_ok=True)

        metadata = {
            "study_type": "pysoa_paper_reproduction_chunk",
            "article_doi": PYSOA_ARTICLE_DOI,
            "suite": chunk["suite"],
            "chunk_id": chunk["id"],
            "algorithm_validation_notes": ALGORITHM_VALIDATION_NOTES,
            "algorithm_table4_parameter_notes": TABLE4_PARAMETER_NOTES,
        }
        print(
            f"[{index}/{len(plan['chunks'])}] Running {chunk['id']} — "
            f"{len(PYSOA_PAPER_ALGORITHM_IDS)} algorithms × {len(chunk['benchmarks'])} benchmarks × {runs} runs."
        )
        run_experiment_suite(
            algorithm_names=list(PYSOA_PAPER_ALGORITHM_IDS),
            benchmark_names=list(chunk["benchmarks"]),
            dimension=int(chunk["dimension"]),
            runs=int(runs),
            max_evals=int(max_evals),
            population_size=int(population_size),
            base_seed=int(base_seed),
            output_dir=work_dir,
            algorithm_configurations=algorithm_configurations,
            experiment_metadata=metadata,
            workers=int(workers),
        )

        run_fields, run_rows = _read_csv(work_dir / "runs.csv")
        conv_fields, conv_rows = _read_csv(work_dir / "convergence.csv")
        expected_chunk_runs = len(PYSOA_PAPER_ALGORITHM_IDS) * len(chunk["benchmarks"]) * runs
        if len(run_rows) != expected_chunk_runs:
            raise RuntimeError(
                f"Chunk {chunk['id']} produced {len(run_rows)} runs; expected {expected_chunk_runs}."
            )
        sampled_rows = _sample_convergence(
            conv_rows, max_evals=max_evals, sample_count=convergence_samples
        )
        _write_csv(part_dir / "runs.csv", run_fields, run_rows)
        _write_csv(part_dir / "convergence.csv", conv_fields, sampled_rows)
        chunk_manifest = {
            "status": "completed",
            "chunk": chunk,
            "plan_sha256": plan_hash,
            "runs_count": len(run_rows),
            "convergence_records_full": len(conv_rows),
            "convergence_records_stored": len(sampled_rows),
            "convergence_policy": f"step-sampled to at most {convergence_samples} points per run",
            "runs_sha256": _sha256(part_dir / "runs.csv"),
            "convergence_sha256": _sha256(part_dir / "convergence.csv"),
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        (part_dir / "chunk_manifest.json").write_text(
            json.dumps(chunk_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        shutil.rmtree(work_dir, ignore_errors=True)
        completed_chunks += 1
        print(f"    Completed {len(run_rows):,} runs; stored {len(sampled_rows):,} convergence points.")

    shutil.rmtree(output / ".work", ignore_errors=True)
    all_run_rows: list[dict[str, str]] = []
    all_convergence_rows: list[dict[str, str]] = []
    run_fields: list[str] = []
    convergence_fields: list[str] = []
    for chunk in plan["chunks"]:
        part_dir = parts_root / chunk["id"]
        if not _part_is_complete(part_dir, plan_hash):
            raise RuntimeError(f"Chunk {chunk['id']} is not complete; final analysis was not created.")
        current_fields, current_rows = _read_csv(part_dir / "runs.csv")
        current_conv_fields, current_conv_rows = _read_csv(part_dir / "convergence.csv")
        if not run_fields:
            run_fields = current_fields
        if not convergence_fields:
            convergence_fields = current_conv_fields
        all_run_rows.extend(current_rows)
        all_convergence_rows.extend(current_conv_rows)

    _write_csv(output / "runs.csv", run_fields, all_run_rows)
    _write_csv(output / "convergence.csv", convergence_fields, all_convergence_rows)

    benchmark_list = sorted({
        benchmark
        for chunk in plan["chunks"]
        for benchmark in chunk["benchmarks"]
    })
    config = {
        "dimension": 30,
        "dimensions": plan["expected_dimensions"],
        "runs": int(runs),
        "max_evals": int(max_evals),
        "population_size": int(population_size),
        "workers": int(workers),
        "base_seed": int(base_seed),
        "success_tolerance_absolute": 1e-8,
        "algorithms": list(PYSOA_PAPER_ALGORITHM_IDS),
        "algorithm_configurations": algorithm_configurations,
        "benchmarks": benchmark_list,
        "seed_policy": "same seed sequence for every algorithm within each benchmark cell",
        "platform_version": __version__,
        "experiment_metadata": {
            "study_type": "pysoa_paper_reproduction",
            "article_doi": PYSOA_ARTICLE_DOI,
            "article_title": "PySOA: a novel bio-inspired python snake optimization algorithm",
            "suites": ["23 classical", "CEC 2017 bound-constrained (29 functions × 4 dimensions)", "CEC 2019 official 100-Digit Challenge (10 functions)"],
            "protocol": {
                "population_size": population_size,
                "iterations_equivalent": max_evals // population_size,
                "max_evals": max_evals,
                "independent_runs": runs,
                "base_seed": base_seed,
                "cec2017_dimensions": list(CEC2017_PYSOA_DIMENSIONS),
                "cec2019_protocol": "official-100-digit per-function dimensions and bounds",
            },
            "algorithm_validation_notes": ALGORITHM_VALIDATION_NOTES,
            "algorithm_table4_parameter_notes": TABLE4_PARAMETER_NOTES,
            "algorithm_parameter_provenance": "The runner applies explicit Table 4 presets to exposed constructor parameters and snapshots all resulting parameters. Dynamic/internal parameters and unresolved Table 4/source mismatches are documented per algorithm; this is not author-code parity certification.",
            "classical_protocol_caveats": {
                "F06": "The article PDF prints the bound as [-100,00]; MORP retains its documented interpretation and flags it for source confirmation.",
                "F08": "The article-reported fmin (-5.66E+03) conflicts with the conventional D=30 Schwefel 2.26 optimum; treat absolute-error/success fields cautiously.",
                "F13": "The article's printed bounds differ from common Penalized-2 reference settings; the article transcription is retained.",
                "F15": "The article-reported optimum differs from the commonly cited Kowalik optimum; formula and table values are not silently reconciled.",
                "F16-F17": "The article's fixed-function bounds differ from common canonical domains.",
                "F19": "The article prints [1,3] bounds with a Hartmann 3D optimum normally defined on [0,1]^3; the reported optimum is outside the printed domain.",
            },
            "provider": provider,
            "convergence_storage": f"Step-sampled to at most {convergence_samples} points per run; final run-level outcomes remain complete.",
            "limitations": [
                "This execution is a computational reproduction using current MORP ports, not a claim of author MATLAB parity.",
                "Several comparator implementations remain paper-derived or provisional; see algorithm_validation_notes.",
                "CEC provider metadata checks do not replace point-by-point official C/MATLAB reference parity.",
                "CEC 2019 uses the official 100-Digit Challenge dimensions and bounds; this differs from the PySOA article's Table 3 for F1-F3.",
                "Classical Appendix A contains reported formula/bounds/optimum discrepancies; these are retained in the suite manifest.",
            ],
        },
    }
    (output / "experiment_config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8"
    )
    execution_manifest = {
        "status": "completed",
        "plan_sha256": plan_hash,
        "suite": suite,
        "completed_chunks": completed_chunks,
        "total_chunks": len(plan["chunks"]),
        "expected_benchmark_cells": plan["expected_benchmark_cells"],
        "algorithms": list(PYSOA_PAPER_ALGORITHM_IDS),
        "runs_per_algorithm_benchmark": runs,
        "expected_run_count": len(PYSOA_PAPER_ALGORITHM_IDS) * plan["expected_benchmark_cells"] * runs,
        "actual_run_count": len(all_run_rows),
        "expected_nfe": len(PYSOA_PAPER_ALGORITHM_IDS) * plan["expected_benchmark_cells"] * runs * max_evals,
        "actual_nfe": sum(int(float(row["nfe"])) for row in all_run_rows),
        "provider": provider,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (output / "reproduction_manifest.json").write_text(
        json.dumps(execution_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    project_root = Path(__file__).resolve().parents[3]
    write_manifest(
        output,
        artifact_type="pysoa_reproduction_result",
        project_metadata=read_project_metadata(project_root),
        context={
            "study_type": "pysoa_paper_reproduction",
            "article_doi": PYSOA_ARTICLE_DOI,
            "suite": suite,
            "plan_sha256": plan_hash,
            "expected_run_count": execution_manifest["expected_run_count"],
            "actual_run_count": execution_manifest["actual_run_count"],
        },
    )
    analytics = analyze_experiment_directory(output)
    summary_fields = list(analytics["summary"][0]) if analytics["summary"] else []
    if summary_fields:
        _write_csv(output / "summary.csv", summary_fields, analytics["summary"])
    execution_manifest["analysis"] = {
        "friedman_tests": len(analytics["friedman"]),
        "paired_wilcoxon_comparisons": len(analytics["pairwise"]),
        "overall_ranked_algorithms": len(analytics["overall_ranking"]),
    }
    (output / "reproduction_manifest.json").write_text(
        json.dumps(execution_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_manifest(
        output,
        artifact_type="pysoa_reproduction_result",
        project_metadata=read_project_metadata(project_root),
        context={
            "study_type": "pysoa_paper_reproduction",
            "article_doi": PYSOA_ARTICLE_DOI,
            "suite": suite,
            "plan_sha256": plan_hash,
            "expected_run_count": execution_manifest["expected_run_count"],
            "actual_run_count": execution_manifest["actual_run_count"],
            "analysis": execution_manifest["analysis"],
        },
    )
    return {
        "status": "completed",
        "output_dir": str(output),
        "runs": len(all_run_rows),
        "nfe": execution_manifest["actual_nfe"],
        "chunks": completed_chunks,
        "friedman_tests": len(analytics["friedman"]),
        "wilcoxon_comparisons": len(analytics["pairwise"]),
        "overall_ranking": analytics["overall_ranking"],
        "provider": provider,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="morp-pysoa-reproduce",
        description="Run the PySOA article's classical and CEC benchmark reproduction matrix.",
    )
    parser.add_argument("--suite", choices=("classical", "cec2017", "cec2019", "all"), default="all")
    parser.add_argument("--smoke", action="store_true", help="Use a short 2-run / 300-NFE pipeline smoke test.")
    parser.add_argument("--runs", type=int, default=None)
    parser.add_argument("--max-evals", type=int, default=None)
    parser.add_argument("--population-size", type=int, default=DEFAULT_POPULATION_SIZE)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE)
    parser.add_argument("--convergence-samples", type=int, default=DEFAULT_CONVERGENCE_SAMPLES)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    runs = args.runs if args.runs is not None else (2 if args.smoke else DEFAULT_RUNS)
    max_evals = args.max_evals if args.max_evals is not None else (300 if args.smoke else DEFAULT_NFE)
    plan = build_reproduction_plan(args.suite, chunk_size=args.chunk_size)
    total_runs = len(PYSOA_PAPER_ALGORITHM_IDS) * plan["expected_benchmark_cells"] * runs
    total_nfe = total_runs * max_evals
    if args.plan_only:
        print(json.dumps({
            "plan": plan,
            "runs_per_algorithm_benchmark": runs,
            "max_evals_per_run": max_evals,
            "expected_runs": total_runs,
            "expected_nfe": total_nfe,
            "provider": cec_provider_info(),
        }, indent=2, ensure_ascii=False))
        return 0

    try:
        result = run_pysoa_reproduction(
            suite=args.suite,
            runs=runs,
            max_evals=max_evals,
            population_size=args.population_size,
            base_seed=args.seed,
            workers=args.workers,
            output_dir=args.output_dir,
            chunk_size=args.chunk_size,
            convergence_samples=args.convergence_samples,
            force=args.force,
        )
    except (RuntimeError, ValueError) as exc:
        print(f"PySOA reproduction could not start: {exc}")
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
