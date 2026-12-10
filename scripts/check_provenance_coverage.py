# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-282B31E385967E0B

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMENTABLE = {
    ".py", ".toml", ".yml", ".yaml", ".cff", ".ts", ".tsx", ".js",
    ".css", ".md", ".html", ".svg",
}
EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "node_modules", "results", "dist", "build",
    "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", "artifacts",
}

def main() -> int:
    dep5 = ROOT / ".reuse" / "dep5"
    if not dep5.is_file() or "Files: *" not in dep5.read_text(encoding="utf-8"):
        print("FAIL: .reuse/dep5 must declare project-wide fallback coverage.")
        return 1

    missing: list[str] = []
    total = 0
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.name in {"dep5", "LICENSE", "NOTICE"}:
            continue
        total += 1
        if path.suffix.lower() in COMMENTABLE or path.name == ".gitignore":
            head = path.read_text(encoding="utf-8", errors="replace")[:600]
            if (
                "SPDX-License-Identifier: Apache-2.0" not in head
                or "MORP-File-ID: MORP-FILE-" not in head
            ):
                missing.append(path.relative_to(ROOT).as_posix())

    if missing:
        print("Files missing SPDX headers:")
        print("\n".join(missing))
        return 1
    print(f"SPDX coverage audit passed for {total} files (comment headers + .reuse/dep5 fallback).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
