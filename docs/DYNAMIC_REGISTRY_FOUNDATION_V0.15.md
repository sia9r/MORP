<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-DYNAMIC-REGISTRY-FOUNDATION-0150
-->

# MORP v0.15.0 — Dynamic Registry & Metadata Foundation

## 1. Purpose

v0.15.0 establishes a shared discovery contract for algorithms, continuous benchmark functions and engineering problems. The goal is to make registry-backed GUI explorers and experiment builders possible without maintaining independent hard-coded catalogs in each UI component.

This release is a foundation layer. It does not yet deliver the complete CEC Explorer, multi-suite Experiment Builder or redesigned GUI.

## 2. Shared tag taxonomy

The new `metaheuristic_lab.metadata` module owns the tag schema and common metadata helpers.

Tag identifiers are namespaced strings, for example:

- `algorithm-family:swarm`
- `algorithm-paradigm:evolutionary-computation`
- `optimization:single-objective`
- `variable-type:continuous`
- `constraint-model:constrained`
- `search-structure:population-based`
- `landscape:multimodal`
- `separability:non-separable`
- `benchmark-suite:cec`
- `cec-year:2017`
- `source:third-party`

The taxonomy keeps separate concepts separate. In particular, landscape modality (unimodal/multimodal) is not the same property as objective count (single-objective/multi-objective).

The tag catalog exposes definitions, groups, entity applicability and classification notes through `/api/v1/metadata/tags`. Registry-supplied extension tags are included as extension-defined tags. Tags are filter metadata, not proof of algorithm quality or benchmark certification.

## 3. Algorithm registry metadata

Algorithm records now expose:

- `tags`: normalized namespaced tags;
- `capabilities`: the capabilities supported by the current MORP optimizer contract;
- `parameter_schema`: a JSON-safe, declarative schema for UI form generation;
- `source`: built-in, entry-point or custom-profile provenance.

Built-in parameter schemas are reused from the existing algorithm catalog. Third-party algorithm entry points may declare additional metadata on the factory/class:

```python
morp_metadata = {
    "family": "swarm",
    "description": "A plugin optimizer.",
    "tags": ["vendor:research-optimizer"],
    "capabilities": {"supports_restart": True},
    "parameters": [
        {
            "key": "learning_rate",
            "label": "Learning rate",
            "type": "number",
            "default": 0.25,
            "min": 0.0,
            "max": 1.0,
            "step": 0.05,
            "description": "Plugin-specific learning rate.",
        }
    ],
}
```

Supported parameter schema types are `integer`, `number`, `boolean`, `string` and `select`. Values must be JSON-safe. Unknown fields, duplicate keys, invalid defaults and invalid numeric ranges are rejected during registration. No executable source or callback is accepted through this metadata contract.

Capabilities derived from the current `OptimizationAlgorithm` interface are conservative: single-objective, continuous variables and `ContinuousProblem` are the current core execution contract. Population-based status and minimum population size are inferred from the factory signature and declared minimum. Plugin-declared capabilities are retained under `capabilities.plugin_declared`; they are not independently verified by MORP.

The current engine does not thereby gain generic discrete, constrained or multiobjective algorithm execution. Engineering optimization remains on its separate problem/solver contract.

## 4. Benchmark metadata and classification provenance

Continuous benchmark records now expose:

- stable `id` and `suite_id`;
- `tags` and `tag_sources`;
- dimension, suite and provider;
- `cec_year`, `function_id` and optional `track` / `track_id`;
- a `classification_status` object for landscape and separability metadata.

Classical function tags are derived from the existing curated benchmark metadata. CEC tags are added only when the provider exposes the relevant classification attributes. A missing provider attribute is not treated as evidence of a hybrid/composition landscape or non-separability.

CEC track names are captured only if the installed provider declares a track field. MORP does not infer a track from a year, function number or display name.

The CEC provider remains optional and external. The new discovery API can request one or more CEC years, but it does not bundle provider code/data or independently certify the provider's technical-report conformance.

## 5. Engineering metadata

Engineering problem metadata now shares the same tag vocabulary for:

- objective mode;
- variable types, including mixed-integer designs;
- constrained/unconstrained status;
- engineering domain and suite;
- source.

Engineering problems remain distinct from `ContinuousProblem` benchmarks and are not automatically inserted into the current continuous batch optimizer.

## 6. API contract

### Algorithm discovery

`GET /api/v1/algorithms`

Optional query parameters:

- `q`: case-insensitive search across ID, name, description and family;
- repeated `tag`: one or more namespaced tags;
- `tag_match=any|all`: OR or AND matching for selected tags;
- `family`: exact family filter.

`GET /api/v1/algorithms/{algorithm_id}` returns the same metadata contract for one algorithm/profile.

### Benchmark discovery

`GET /api/v1/benchmarks?dimension=30`

Optional query parameters:

- repeated `cec_year`: include only the selected CEC years alongside built-in/plugin benchmarks;
- `q`: search;
- repeated `tag`;
- `tag_match=any|all`;
- `suite`: exact suite filter.

`GET /api/v1/benchmarks/suites` accepts repeated `cec_year` to narrow suite status.

### Engineering problem discovery

`GET /api/v1/engineering/problems` also supports `q`, repeated `tag`, `tag_match=any|all` and exact `category` filtering. Engineering records retain their separate constrained-design execution contract.

### Shared taxonomy and discovery snapshot

- `GET /api/v1/metadata/tags?entity_type=all`
- `GET /api/v1/registry/overview?dimension=30`

The overview is a single discovery snapshot containing algorithms, executable continuous benchmarks, engineering problems, suite availability and the tag catalog.

### CEC discovery

`GET /api/v1/cec/catalog?dimension=30&year=2017&year=2022`

The endpoint returns supported years, provider status, functions for the selected years, diagnostics and any track names explicitly supplied by the provider. If no years are selected, it returns the available year choices and provider status without loading all function classes.

If the optional provider is not installed, selected years return per-year `not_installed` diagnostics and no executable CEC functions.

## 7. Compatibility and limitations

- Existing `/api/v1/algorithms`, `/api/v1/benchmarks`, suite, engineering and experiment routes remain available. Existing response fields are retained; new fields are additive.
- The existing batch runner still executes its current algorithm × benchmark × run matrix. This release does not yet add a separate multi-suite experiment-plan schema.
- The CEC adapter still adapts supported functions to `ContinuousProblem`. Multiobjective CEC tracks, discrete CEC tracks and track-specific execution contracts are not implemented by this release.
- The current web UI has not yet been converted to consume the new tag filters or registry overview. That is a later UI/UX stage.
- A registry tag is descriptive metadata. It is not a scientific validation result.
- Provider-declared plugin capabilities are declarations and must be checked before being used in a research claim.

## 8. Next increments

The next release should build the CEC and multi-benchmark explorer on this API foundation: select multiple suites and years, expose only provider-declared tracks, filter functions by tags, and create an explicit selected-function set. The following increment should introduce a validated experiment plan that can represent multiple suites, dimensions and per-algorithm parameter sets. The GUI should then consume the same registry schema rather than maintaining parallel hard-coded lists.
