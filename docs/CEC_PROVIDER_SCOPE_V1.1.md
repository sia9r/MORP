<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP -->

# MORP CEC provider setup and coverage

## Default first-run behavior

The cross-platform MORP launcher checks whether the pinned `opfunu-core==2026.0` distribution is installed in MORP's project-local `.venv`. If it is absent, the launcher displays the source, GPL-3.0-only license and coverage scope, then offers to install the `cec` project extra. The default response is yes; the user can decline and continue using MORP without provider-backed CEC functions. If the network or package installation fails, the core MORP application still starts and the Explorer reports that CEC is unavailable.

Manual installation from the project root is:

```bash
python -m pip install -e ".[cec]"
```

## Default Explorer selection

The Benchmark & CEC Explorer selects the provider-documented years by default: 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022. The selected dimension is passed to the provider adapter.

## Coverage and diagnostics

The current adapter exposes compatible continuous, scalar, single-objective functions. It does not claim that every CEC competition year, technical-report revision, multiobjective track, constrained track, discrete track or dimension is covered. For each suite and selected dimension, the API reports discovered, loaded and skipped function counts. A suite is `available` when all discovered functions are loaded, `partial` when some are loaded and some skipped, and `no_compatible_functions` when none can be loaded. Partial suites remain executable for their successfully loaded functions; skipped functions are not silently represented as available.

Provider-reported optimum metadata is checked by the adapter where possible. This is not an independent CEC certification or a substitute for validating a competition's technical report and official reference data.

## Third-party license

OPFUNU-core is a separately downloaded third-party distribution under GPL-3.0-only. Its code is not vendored in the MORP source ZIP. See `THIRD_PARTY_NOTICES.md` for project attribution and citation information. Anyone redistributing an environment that includes OPFUNU-core must review and comply with its license and preserve its notices.
