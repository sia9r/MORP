<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-PLUGIN-MANAGER-DOC-V020-0001
-->

# MORP v0.20.0 — Plugin Ecosystem & Provider Manager

## Scope

MORP already supported Python package entry points for algorithms (`morp.algorithms`), continuous benchmark providers (`morp.benchmarks`) and engineering problem factories (`morp.engineering`). Before v0.20.0, discovery and loading were automatic, with diagnostics exposed through separate or partial API responses. This release adds one metadata inventory and a local activation policy shared by all three registries.

## Discovery contract

`PluginManager.list_plugins()` reads the installed entry-point metadata through `importlib.metadata`. It does not call `EntryPoint.load()`. The inventory includes the entry-point name/group/target and, when available, distribution name, distribution version, declared license and package summary. Missing package metadata is represented as unknown; MORP does not infer a license or claim that a plugin is safe or scientifically valid.

Supported entry-point groups:

- `morp.algorithms`
- `morp.benchmarks`
- `morp.engineering`

## Activation policy

Third-party plugins are enabled by default to preserve the behavior of earlier releases. Explicitly disabled plugin keys are persisted in `results/plugin_policy.json`, using schema version `1.0`. The file is local runtime state and is excluded from release archives with the existing `results` packaging exclusion.

Each registry checks the activation policy before calling `EntryPoint.load()`. A disabled plugin is recorded with status `disabled` and is not imported by that registry discovery. Re-enabling removes the key from the disabled list. State changes take effect on the next registry discovery; a job that has already started is not interrupted.

## API

- `GET /api/v1/plugins` returns the unified inventory, per-registry load diagnostics, benchmark suite status and management boundaries.
- `POST /api/v1/plugins/state` accepts `{ "group": "algorithms|benchmarks|engineering", "name": "entry-point-name", "enabled": true|false }` and updates the local policy.

The API does not install/uninstall Python distributions, fetch packages, upload source files or execute code supplied through the browser. Package installation remains an operator-managed environment action. The manager controls whether an already-installed entry point is imported during subsequent registry discovery. The workspace also displays the existing benchmark suite catalog, including CEC provider availability, discovered function counts, provider versions and declared license/install notes where available; it does not install the optional CEC provider itself.

## Security and research limitations

Python entry-point plugins are executable code. Enabling a plugin can import and execute code from the installed distribution. Operators should review package provenance, source, dependencies and licensing before enabling it. Metadata discovery alone is not a security audit. The API is intended for MORP's local-workspace deployment and has no user authentication or multi-tenant authorization; do not expose it to untrusted networks without adding an authentication and authorization layer.

A plugin's declared capabilities, tags, equations, reference data and license are declarations supplied by the package. They are not independent MORP certifications. The existing execution boundaries remain unchanged: algorithm plugins must satisfy the `OptimizationAlgorithm` contract, benchmark plugins currently return `ContinuousProblem` instances, and engineering plugins return `EngineeringProblem` factories.

## Compatibility

- Existing plugins remain enabled by default, so prior installations keep their discovery behavior unless an operator explicitly disables an entry point.
- Built-in algorithms, classical benchmarks and engineering formulations are not managed as third-party plugins and cannot be disabled through this endpoint.
- Existing algorithm, benchmark, engineering, experiment and workflow API contracts are retained.
