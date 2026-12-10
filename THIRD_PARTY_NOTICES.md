<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP -->

# Third-party notices

## OPFUNU-core

MORP can optionally install OPFUNU-core automatically from PyPI when the user approves the first-run CEC provider prompt.

- Distribution: `opfunu-core==2026.0`
- Import package: `opfunu`
- License: GNU General Public License v3.0 only (GPL-3.0-only)
- Project: https://github.com/ltsim/opfunu-core
- PyPI: https://pypi.org/project/opfunu-core/
- Documentation: https://ltsim.github.io/opfunu-core/
- Citation: Van Thieu, N. (2024). *Opfunu: An Open-source Python Library for Optimization Benchmark Functions*. Journal of Open Research Software, 12(1), 8. https://doi.org/10.5334/jors.508

OPFUNU-core is a third-party package. Its source code is not copied into or vendored in the MORP source archive. It is installed into MORP's project-local Python environment only after the user accepts the first-run provider prompt. Users redistributing an environment that includes OPFUNU-core must review and comply with GPL-3.0-only and preserve the provider's notices.

MORP's adapter currently exposes compatible continuous, scalar single-objective functions for provider-documented CEC years 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022. It does not claim complete coverage of every CEC competition year, multiobjective track, constrained track, discrete track, dimension or technical-report variant. Functions skipped by the provider adapter are reported in suite diagnostics.
