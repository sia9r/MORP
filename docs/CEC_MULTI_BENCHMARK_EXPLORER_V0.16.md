<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CEC-MULTI-BENCHMARK-EXPLORER-0160
-->

# MORP v0.16.0 — CEC & Multi-Benchmark Explorer

## 1. Purpose

v0.16.0 turns the v0.15 registry metadata into a usable multi-suite benchmark discovery workflow. Researchers can select multiple registered suites, load selected provider-supported CEC years, inspect individual functions, filter by declared scientific metadata, and add selected functions to the existing Experiment Studio.

This increment reuses the current continuous benchmark registry and batch experiment runner. It does not introduce a new optimizer contract or claim that all CEC competition tracks are implemented.

## 2. Multi-suite registry discovery

`GET /api/v1/benchmarks/suites?dimension=30` reports:

- the built-in Classical suite;
- one selectable CEC suite entry for each provider-supported year;
- third-party benchmark suites discovered from `morp.benchmarks` entry points.

Plugin suite rows are derived from actual registered benchmark records. Their suite ID, count, provider and license note come from the plugin's registered metadata. A plugin that fails to load does not appear as an executable suite; its diagnostics remain available from `/api/v1/plugins`.

CEC year entries remain visible when the optional provider is not installed. In that case they are marked `not_installed` and have zero executable functions. The GUI permits selecting the year as an intended suite choice, but it does not fabricate function records or run unavailable functions.

## 3. CEC function discovery

`GET /api/v1/cec/catalog?dimension=30&year=2017&year=2022` loads only the explicitly selected years. The response includes provider information, selected years, executable functions, provider-declared tracks, per-year function counts, discovered function IDs and provider diagnostics.

Optional repeated filters:

- `function_id`: one or more numeric function IDs;
- `track`: one or more exact provider-declared track names;
- `tag`: one or more namespaced metadata tags;
- `tag_match=any|all`: OR/AND matching for tags;
- `q`: case-insensitive search.

The `tracks` list is derived from the loaded provider records. MORP does not infer a Track from a CEC year, function number or display name. If the provider does not expose track metadata, no Track choices are shown.

Landscape tags (`landscape:unimodal`, `landscape:multimodal`, `landscape:hybrid`, `landscape:composition`) and separability tags are included only when supported by provider metadata. Absence of a classification is not converted into a negative classification.

## 4. General benchmark filtering

`GET /api/v1/benchmarks` supports the following optional repeated parameters:

- `cec_year`: selected CEC years;
- `suite`: suite names or stable suite IDs;
- `function_id`: CEC function IDs;
- `track`: exact track names;
- `landscape`: exact landscape metadata values;
- `separability`: exact separability metadata values;
- `tag` and `tag_match=any|all`;
- `q`: text search;
- `include_cec=false`: exclude optional CEC provider discovery while retaining built-in and plugin benchmarks.

The response remains a list of executable `ContinuousProblem` benchmark records. Existing fields remain available; the filters narrow discovery without changing the execution contract.

## 5. Web interface

The Function Explorer is upgraded to a Benchmark & CEC Explorer:

1. Suite cards are generated from `/benchmarks/suites`; multiple suites can be selected at once.
2. Selecting one or more CEC year cards requests only those years from `/cec/catalog`.
3. Functions from the selected Classical, CEC and plugin suites are merged into the active benchmark catalog.
4. Landscape and separability filters are populated from `/metadata/tags`.
5. Track filters are shown only for Track values actually declared by the selected provider records.
6. A numeric Function ID filter and text search narrow the visible functions.
7. Each function can be independently added to or removed from the Experiment Studio selection. Landscape comparison remains a separate action.
8. The existing Experiment Studio consumes the selected function names through its current algorithm × benchmark × run matrix.

Changing the selected suite set or dimension refreshes the catalog and removes selections that are no longer available in the active catalog. This prevents stale benchmark names from being submitted to a new experiment.

## 6. API compatibility and execution boundary

The existing `/api/v1/experiments/jobs` and `/api/v1/experiments/run` request shapes remain unchanged. The batch runner still accepts a list of registered benchmark names, and the selected suites are a discovery/UI workflow rather than a new persistent experiment-plan schema.

CEC functions exposed by this release are still adapted to MORP's `ContinuousProblem` interface. Therefore this release covers the provider's compatible continuous single-objective functions only. It does not add track-specific multiobjective CEC execution, discrete CEC execution, constrained CEC execution, or a generalized multi-problem-family optimizer engine.

The optional OPFUNU-compatible provider remains external, GPL-3.0 and separately installed. Provider integration metadata checks do not constitute independent certification against every CEC technical report, function definition, or competition track.

## 7. Validation boundary

Regression tests cover:

- multi-year CEC discovery;
- function ID, Track, tag and text filters;
- multiple suite-name/ID filters;
- exclusion of optional CEC loading;
- dynamic plugin suite discovery and license metadata;
- suite selection API compatibility;
- preservation of the existing benchmark, experiment and engineering tests.

The local test suite does not install or validate the external CEC provider. Live CEC coverage, frontend production build and external CI matrix results must be recorded separately when those environments are available.
