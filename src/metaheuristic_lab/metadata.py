# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-DYNAMIC-METADATA-0150

"""Shared metadata, taxonomy and filtering contracts for dynamic MORP discovery."""

from __future__ import annotations

import inspect
import json
import re
from typing import Any, Iterable, Mapping, Sequence

TAG_SCHEMA_VERSION = "1.0"


def slugify(value: Any) -> str:
    """Convert a display value to a stable, lowercase identifier segment."""
    text = str(value).strip().casefold()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "unknown"


def normalize_tag_id(value: Any) -> str:
    """Normalize a namespaced tag; unqualified plugin tags enter the custom namespace."""
    text = str(value).strip()
    if not text:
        raise ValueError("tag identifiers must be non-empty")
    if ":" in text:
        group, label = text.split(":", 1)
        if not group.strip() or not label.strip():
            raise ValueError(f"invalid tag identifier: {value!r}")
        return f"{slugify(group)}:{slugify(label)}"
    return f"custom:{slugify(text)}"


_TAG_ROWS = [
    ("algorithm-family", "baseline", "Algorithm family", "Simple reference or baseline optimizers.", ["algorithm"]),
    ("algorithm-family", "swarm", "Algorithm family", "Swarm-intelligence optimizers.", ["algorithm"]),
    ("algorithm-family", "evolutionary", "Algorithm family", "Evolutionary and population-variation optimizers.", ["algorithm"]),
    ("algorithm-family", "trajectory", "Algorithm family", "Single-trajectory or single-solution optimizers.", ["algorithm"]),
    ("algorithm-family", "plugin", "Algorithm family", "Third-party or plugin-defined family.", ["algorithm"]),
    ("algorithm-paradigm", "swarm-intelligence", "Algorithm paradigm", "Swarm-intelligence search paradigm.", ["algorithm"]),
    ("algorithm-paradigm", "evolutionary-computation", "Algorithm paradigm", "Evolutionary-computation search paradigm.", ["algorithm"]),
    ("algorithm-paradigm", "trajectory-search", "Algorithm paradigm", "Trajectory or single-solution search paradigm.", ["algorithm"]),
    ("algorithm-paradigm", "baseline", "Algorithm paradigm", "Baseline or reference search method.", ["algorithm"]),
    ("optimization", "single-objective", "Objective model", "One scalar objective is minimized.", ["algorithm", "benchmark", "engineering"]),
    ("optimization", "multi-objective", "Objective model", "Two or more objectives are optimized.", ["algorithm", "benchmark", "engineering"]),
    ("variable-type", "continuous", "Variable type", "Real-valued continuous decision variables.", ["algorithm", "benchmark", "engineering"]),
    ("variable-type", "integer", "Variable type", "Integer decision variables.", ["algorithm", "engineering"]),
    ("variable-type", "binary", "Variable type", "Binary decision variables.", ["engineering"]),
    ("variable-type", "discrete", "Variable type", "Finite or stepped discrete decision variables.", ["engineering"]),
    ("variable-type", "mixed-integer", "Variable type", "A combination of continuous and discrete variables.", ["engineering"]),
    ("constraint-model", "constrained", "Constraint model", "The problem declares explicit constraints.", ["algorithm", "benchmark", "engineering"]),
    ("constraint-model", "unconstrained", "Constraint model", "No explicit constraints are declared by the problem interface.", ["algorithm", "benchmark", "engineering"]),
    ("search-structure", "population-based", "Search structure", "The algorithm maintains a population of candidate solutions.", ["algorithm"]),
    ("search-structure", "single-solution", "Search structure", "The algorithm advances a single incumbent or trajectory.", ["algorithm"]),
    ("landscape", "unimodal", "Landscape", "A unimodal objective landscape, when declared by its source.", ["benchmark"]),
    ("landscape", "multimodal", "Landscape", "A multimodal objective landscape, when declared by its source.", ["benchmark"]),
    ("landscape", "hybrid", "Landscape", "A hybrid landscape, when declared by its source.", ["benchmark"]),
    ("landscape", "composition", "Landscape", "A composition landscape, when declared by its source.", ["benchmark"]),
    ("separability", "separable", "Separability", "A separable objective, when declared by its source.", ["benchmark"]),
    ("separability", "non-separable", "Separability", "A non-separable objective, when declared by its source.", ["benchmark"]),
    ("benchmark-suite", "classical", "Benchmark suite", "MORP's built-in classical function suite.", ["benchmark"]),
    ("benchmark-suite", "cec", "Benchmark suite", "A CEC competition suite supplied by an external provider.", ["benchmark"]),
    ("benchmark-suite", "engineering", "Benchmark suite", "An engineering design or dispatch problem.", ["engineering"]),
    ("benchmark-suite", "plugin", "Benchmark suite", "A benchmark supplied by an extension plugin.", ["benchmark"]),
    ("source", "builtin", "Source", "Bundled MORP implementation.", ["algorithm", "benchmark", "engineering"]),
    ("source", "third-party", "Source", "Third-party provider or extension implementation.", ["algorithm", "benchmark", "engineering"]),
    ("source", "custom-profile", "Source", "User-created parameter profile based on a registered algorithm.", ["algorithm"]),
    ("source", "custom", "Source", "User-created problem or benchmark definition.", ["benchmark", "engineering"]),
    ("feature", "parallel-runs", "Execution feature", "Independent runs can be dispatched through MORP's bounded runner.", ["algorithm"]),
    ("feature", "parameter-schema", "Execution feature", "A safe, declarative parameter schema is available.", ["algorithm"]),
]

TAG_DEFINITIONS: tuple[dict[str, Any], ...] = tuple(
    {
        "id": f"{group}:{key}",
        "group": group,
        "label": label,
        "value": key,
        "description": description,
        "entity_types": entity_types,
        "classification_basis": "MORP taxonomy; applied only when supported by registry metadata or interface contract.",
    }
    for group, key, label, description, entity_types in _TAG_ROWS
)


def validate_parameter_schema(value: Any, *, source: str = "plugin") -> tuple[dict[str, Any], ...]:
    """Validate a JSON-safe parameter schema without accepting executable values."""
    if value is None:
        return ()
    if not isinstance(value, (list, tuple)):
        raise TypeError(f"{source} parameter schema must be a list of objects")
    allowed_types = {"integer", "number", "boolean", "string", "select"}
    allowed_keys = {
        "key", "label", "type", "default", "min", "max", "step",
        "description", "options", "required",
    }
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, raw in enumerate(value):
        if not isinstance(raw, Mapping):
            raise TypeError(f"{source} parameter schema item {index} must be an object")
        item = dict(raw)
        key = item.get("key")
        kind = item.get("type")
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", key):
            raise ValueError(f"{source} parameter schema item {index} has an invalid key")
        if key in seen:
            raise ValueError(f"{source} parameter schema contains duplicate key {key!r}")
        seen.add(key)
        if kind not in allowed_types:
            raise ValueError(f"{source} parameter {key!r} has unsupported type {kind!r}")
        unknown = set(item) - allowed_keys
        if unknown:
            raise ValueError(
                f"{source} parameter {key!r} contains unsupported fields: {', '.join(sorted(unknown))}"
            )
        if "default" not in item:
            raise ValueError(f"{source} parameter {key!r} must declare a default")
        default = item["default"]
        if kind in {"integer", "number"}:
            if isinstance(default, bool) or not isinstance(default, (int, float)):
                raise ValueError(f"{source} parameter {key!r} default must be numeric")
            if kind == "integer" and not float(default).is_integer():
                raise ValueError(f"{source} parameter {key!r} default must be an integer")
            for bound in ("min", "max", "step"):
                if bound in item and (
                    isinstance(item[bound], bool) or not isinstance(item[bound], (int, float))
                ):
                    raise ValueError(f"{source} parameter {key!r} {bound} must be numeric")
            if "min" in item and "max" in item and float(item["min"]) > float(item["max"]):
                raise ValueError(f"{source} parameter {key!r} has min greater than max")
            if "min" in item and float(default) < float(item["min"]):
                raise ValueError(f"{source} parameter {key!r} default is below min")
            if "max" in item and float(default) > float(item["max"]):
                raise ValueError(f"{source} parameter {key!r} default is above max")
        elif kind == "boolean":
            if not isinstance(default, bool):
                raise ValueError(f"{source} parameter {key!r} default must be boolean")
        elif kind == "string":
            if not isinstance(default, str):
                raise ValueError(f"{source} parameter {key!r} default must be a string")
        elif kind == "select":
            options = item.get("options")
            if not isinstance(options, list) or not options:
                raise ValueError(f"{source} select parameter {key!r} must declare options")
            if default not in options:
                raise ValueError(f"{source} select parameter {key!r} default must be one of its options")
        try:
            json.dumps(item, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{source} parameter {key!r} must contain JSON-safe values") from exc
        normalized_item = {
            "key": key,
            "label": str(item.get("label", key)),
            "type": kind,
            "default": default,
            "description": str(item.get("description", "")),
            "required": bool(item.get("required", True)),
        }
        for field in ("min", "max", "step", "options"):
            if field in item:
                normalized_item[field] = list(item[field]) if field == "options" else item[field]
        normalized.append(normalized_item)
    return tuple(normalized)


def algorithm_capabilities(
    factory: Any = None,
    *,
    explicit: Mapping[str, Any] | None = None,
    parameter_schema: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Describe only the capabilities supported by the current optimizer contract."""
    try:
        signature = inspect.signature(factory).parameters if factory is not None else {}
    except (TypeError, ValueError):
        signature = {}
    minimum = int(getattr(factory, "minimum_population_size", 1)) if factory is not None else 1
    population_based = "population_size" in signature or minimum > 1
    result: dict[str, Any] = {
        "objective_modes": ["single-objective"],
        "variable_types": ["continuous"],
        "constraint_models": ["unconstrained"],
        "problem_interfaces": ["ContinuousProblem"],
        "population_based": population_based,
        "minimum_population_size": max(1, minimum),
        "parallel_runs": True,
        "parameter_schema_available": bool(parameter_schema),
        "parameter_count": len(parameter_schema),
    }
    if explicit:
        if not isinstance(explicit, Mapping):
            raise TypeError("plugin capabilities must be a mapping")
        try:
            json.dumps(dict(explicit), allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("plugin capabilities must contain JSON-safe values") from exc
        # Plugin-declared capabilities are retained as declarations, not independently verified.
        result["plugin_declared"] = dict(explicit)
    return result


def algorithm_tags(
    *,
    family: str,
    source: str = "builtin",
    population_based: bool = True,
    explicit: Iterable[Any] = (),
) -> list[str]:
    tags = {
        normalize_tag_id(f"algorithm-family:{family or 'plugin'}"),
        "optimization:single-objective",
        "variable-type:continuous",
        "constraint-model:unconstrained",
        "search-structure:population-based" if population_based else "search-structure:single-solution",
        "feature:parallel-runs",
        "source:third-party" if source.startswith("entry-point:") or source == "third-party" else "source:builtin",
    }
    paradigm = {
        "swarm": "algorithm-paradigm:swarm-intelligence",
        "evolutionary": "algorithm-paradigm:evolutionary-computation",
        "trajectory": "algorithm-paradigm:trajectory-search",
        "baseline": "algorithm-paradigm:baseline",
    }.get((family or "").casefold())
    if paradigm:
        tags.add(paradigm)
    for tag in explicit:
        tags.add(normalize_tag_id(tag))
    return sorted(tags)


def benchmark_tags(
    metadata: Mapping[str, Any],
    *,
    family: str = "classical",
    provider: str = "MORP",
    dimension: int | None = None,
) -> tuple[list[str], dict[str, str]]:
    tags: set[str] = set()
    sources: dict[str, str] = {}

    def add(tag: str, source: str) -> None:
        normalized = normalize_tag_id(tag)
        tags.add(normalized)
        sources[normalized] = source

    explicit = metadata.get("tags", ())
    if isinstance(explicit, (list, tuple, set)):
        for tag in explicit:
            add(str(tag), "explicit benchmark metadata")

    suite = str(metadata.get("suite", family or "")).casefold()
    cec_year = metadata.get("cec_year")
    if cec_year is not None:
        add("benchmark-suite:cec", "CEC provider metadata")
        add(f"cec-year:{cec_year}", "CEC provider metadata")
    elif "engineering" in suite:
        add("benchmark-suite:engineering", "benchmark suite metadata")
    elif "classical" in suite:
        add("benchmark-suite:classical", "benchmark suite metadata")
    elif suite and not suite.startswith("plugin:"):
        add(f"benchmark-suite:{slugify(suite)}", "benchmark suite metadata")
    else:
        add("benchmark-suite:plugin", "benchmark provider registration")

    provider_text = str(metadata.get("provider", provider))
    source = "source:builtin" if provider_text.casefold() in {"morp", "morp built-in implementations"} else "source:third-party"
    add(source, "provider metadata")

    add("optimization:single-objective", "ContinuousProblem interface")
    add("variable-type:continuous", "ContinuousProblem interface")
    add("constraint-model:unconstrained", "ContinuousProblem interface")

    landscape = str(metadata.get("landscape", "")).casefold()
    if "unimodal" in landscape:
        add("landscape:unimodal", "landscape metadata")
    if "multimodal" in landscape:
        add("landscape:multimodal", "landscape metadata")
    if "hybrid" in landscape:
        add("landscape:hybrid", "landscape metadata")
    if "composition" in landscape:
        add("landscape:composition", "landscape metadata")

    separability = str(metadata.get("separability", "")).casefold()
    if separability.startswith("separable") and not separability.startswith("non-separable"):
        add("separability:separable", "separability metadata")
    elif separability.startswith("non-separable"):
        add("separability:non-separable", "separability metadata")

    track = metadata.get("track") or metadata.get("track_name")
    if track and cec_year is not None:
        add(f"cec-track:{slugify(track)}", "CEC provider track metadata")
    if dimension is not None:
        add(f"dimension:{dimension}", "requested benchmark dimension")
    return sorted(tags), sources


def engineering_tags(problem: Any, *, source: str = "builtin") -> list[str]:
    objective_names = tuple(
        getattr(problem, "objective_labels", None) or (getattr(problem, "objective_name", "objective"),)
    )
    variables = tuple(getattr(problem, "variables", ()))
    kinds = {str(getattr(item, "kind", "real")) for item in variables}
    tags = {
        "benchmark-suite:engineering",
        "optimization:multi-objective" if len(objective_names) > 1 else "optimization:single-objective",
        "constraint-model:constrained" if getattr(problem, "constraints", ()) else "constraint-model:unconstrained",
        (
            "source:third-party" if source.startswith("entry-point:") or source == "third-party"
            else "source:custom" if source == "custom"
            else "source:builtin"
        ),
    }
    if kinds == {"real"} or not kinds:
        tags.add("variable-type:continuous")
    else:
        for kind in kinds:
            if kind == "real":
                tags.add("variable-type:continuous")
            elif kind in {"integer", "binary", "discrete"}:
                tags.add(f"variable-type:{kind}")
        if "real" in kinds and kinds & {"integer", "binary", "discrete"}:
            tags.add("variable-type:mixed-integer")
    category = slugify(getattr(problem, "category", "engineering"))
    tags.add(f"engineering-domain:{category}")
    return sorted(tags)


def filter_records(
    records: Sequence[Mapping[str, Any]],
    *,
    query: str | None = None,
    tags: Sequence[str] = (),
    tag_match: str = "any",
    family: str | None = None,
    suite: str | None = None,
    category: str | None = None,
) -> list[dict[str, Any]]:
    if tag_match not in {"any", "all"}:
        raise ValueError("tag_match must be 'any' or 'all'")
    requested_tags = {normalize_tag_id(item) for item in tags}
    needle = (query or "").strip().casefold()
    family_filter = (family or "").strip().casefold()
    suite_filter = (suite or "").strip().casefold()
    category_filter = (category or "").strip().casefold()
    output: list[dict[str, Any]] = []
    for record in records:
        record_tags = set(record.get("tags", ()))
        if requested_tags:
            matched = requested_tags & record_tags
            if (tag_match == "all" and matched != requested_tags) or (
                tag_match == "any" and not matched
            ):
                continue
        if family_filter and str(record.get("family", "")).casefold() != family_filter:
            continue
        if suite_filter and str(record.get("suite", "")).casefold() != suite_filter:
            continue
        if category_filter and str(record.get("category", "")).casefold() != category_filter:
            continue
        if needle:
            searchable = " ".join(
                str(record.get(key, ""))
                for key in (
                    "id", "name", "display_name", "description", "summary",
                    "family", "suite", "category", "function_id",
                )
            ).casefold()
            if needle not in searchable:
                continue
        output.append(dict(record))
    return output


def tag_catalog(
    *,
    entity_type: str = "all",
    records: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    allowed_entities = {"algorithm", "benchmark", "engineering", "all"}
    if entity_type not in allowed_entities:
        raise ValueError(f"entity_type must be one of {sorted(allowed_entities)}")
    rows = [dict(item) for item in TAG_DEFINITIONS if entity_type == "all" or entity_type in item["entity_types"]]
    known = {item["id"] for item in rows}
    for record in records:
        for raw_tag in record.get("tags", ()):
            tag_id = normalize_tag_id(raw_tag)
            if tag_id in known:
                continue
            group, value = tag_id.split(":", 1)
            rows.append({
                "id": tag_id,
                "group": group,
                "label": group.replace("-", " ").title(),
                "value": value,
                "description": "Extension-defined tag supplied by registry metadata.",
                "entity_types": [entity_type] if entity_type != "all" else ["algorithm", "benchmark", "engineering"],
                "classification_basis": "Plugin or custom registry metadata; not independently verified by MORP.",
            })
            known.add(tag_id)
    rows.sort(key=lambda item: (item["group"], item["value"]))
    groups: dict[str, dict[str, Any]] = {}
    for item in rows:
        group = item["group"]
        groups.setdefault(group, {
            "id": group,
            "label": item["label"],
            "tags": [],
        })["tags"].append(item)
    return {
        "schema_version": TAG_SCHEMA_VERSION,
        "entity_type": entity_type,
        "groups": list(groups.values()),
        "tags": rows,
    }


def benchmark_record(problem: Any) -> dict[str, Any]:
    """Serialize a ContinuousProblem with stable identity and normalized metadata."""
    details = dict(getattr(problem, "metadata", {}) or {})
    lower, upper = problem.bounds()
    provider = str(details.get("provider", "MORP"))
    tags, tag_sources = benchmark_tags(
        details,
        family=str(getattr(problem, "family", "classical")),
        provider=provider,
        dimension=int(problem.dimension),
    )
    name = str(problem.name)
    suite = str(details.get("suite", getattr(problem, "family", "Classical")))
    return {
        "id": str(details.get("benchmark_id", slugify(name))),
        "name": name,
        "display_name": name,
        "dimension": int(problem.dimension),
        "family": str(getattr(problem, "family", "classical")),
        "lower_bound": float(lower.min()),
        "upper_bound": float(upper.max()),
        "lower_bounds": lower.tolist(),
        "upper_bounds": upper.tolist(),
        "optimum": float(problem.optimum),
        "equation": str(details.get("equation", "See benchmark provider documentation.")),
        "description": str(details.get("description", name)),
        "landscape": str(details.get("landscape", "Not classified by provider")),
        "separability": str(details.get("separability", "Not declared")),
        "convexity": str(details.get("convexity", "Not declared")),
        "smoothness": str(details.get("smoothness", "Not declared")),
        "optimum_position": str(details.get("optimum_position", "Not declared")),
        "visualization_bounds": details.get(
            "visualization_bounds",
            [float(lower.min()), float(upper.max())],
        ),
        "plot_note": str(details.get("plot_note", "2D slice; inspect provider metadata for interpretation.")),
        "is_executable": True,
        "suite": suite,
        "suite_id": str(details.get("suite_id", slugify(suite))),
        "provider": provider,
        "provider_license": details.get("provider_license", "Apache-2.0"),
        "cec_year": details.get("cec_year"),
        "function_id": details.get("function_id"),
        "track": details.get("track"),
        "track_id": (
            slugify(details["track"]) if details.get("track") else None
        ),
        "tags": tags,
        "tag_sources": tag_sources,
        "classification_status": {
            "landscape": details.get("landscape_classification_source", "benchmark metadata"),
            "separability": details.get("separability_classification_source", "benchmark metadata"),
        },
    }
