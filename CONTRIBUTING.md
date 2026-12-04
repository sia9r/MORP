<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-7100FC4FD99CB794
-->

# Contributing
- Cite the original paper/DOI and identify the original source repository.
- Check third-party licenses before importing code or data.
- Keep original and improved algorithm implementations separate.
- Document deviations from published equations and reference code.
- Add tests and reproducible smoke experiments.
- Never mark a CEC suite validated without authoritative numerical checks.
- Include constraints, feasibility tolerances, and reference provenance for engineering problems.
Run `python -m pip install -e ".[dev]"`, `python -m pytest`, and `ruff check src tests`.
