# Third-party notices

## OPFUNU-core 2026.0

- Distribution: `opfunu-core==2026.0`
- Upstream: https://github.com/ltsim/opfunu-core
- PyPI: https://pypi.org/project/opfunu-core/
- Version source: the user-supplied `opfunu_core-2026.0-py3-none-any.whl`
- License: GNU General Public License v3.0 only (`GPL-3.0-only`)
- Full license text: `vendor/opfunu_core-2026.0.dist-info/licenses/LICENSE.md`
- Citation requested by upstream: Van Thieu, N. (2024). *Opfunu: An Open-source Python Library for Optimization Benchmark Functions*. Journal of Open Research Software, 12(1), 8. https://doi.org/10.5334/jors.508

MORP vendors the upstream `opfunu` source package and benchmark data under `vendor/` so CEC benchmark data is available offline and does not need a separate download at launch. The vendored component remains separately identified and licensed under GPL-3.0-only; MORP's own source files retain their existing license notices.

OPFUNU-core documents CEC function modules for 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022. This does not imply support for every competition track, variant, or dimension. MORP's adapter reports function counts and unsupported dimensions explicitly.

## CEC 2017 coverage note

The uploaded OPFUNU-core 2026.0 wheel exposes CEC-2017 classes F1-F29, including F2. The final official bound-constrained competition suite excludes F2 and includes F30. Consequently this bundled provider yields 28 executable official-suite functions (F1 and F3-F29) and does not contain F30. MORP reports this as partial coverage rather than silently claiming a complete 29-function official suite. The missing F30 is not fabricated or substituted.
