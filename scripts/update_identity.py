# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-10DB040EC2C4044E

#!/usr/bin/env python3
"""Update MORP's project name, citation author, and GitHub repository identity."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs" / "project.json"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--name", help="Repository/project name (default: current config)")
parser.add_argument("--author", help="Preferred citation/maintainer name (default: current config)")
parser.add_argument("--github-username", help="GitHub account name (default: current config)")
args = parser.parse_args()

config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
old_name = config.get("name", "MORP")
old_author = config.get("author", "sia9r")
old_username = config.get("github_username", "sia9r")

new_name = args.name or old_name
new_author = args.author or old_author
new_username = args.github_username or old_username

old_repo = config.get("repository_url", f"https://github.com/{old_username}/{old_name}")
old_pages = config.get("documentation_url", f"https://{old_username}.github.io/{old_name}/")
new_repo = f"https://github.com/{new_username}/{new_name}"
new_pages = f"https://{new_username}.github.io/{new_name}/"

config.update(
    name=new_name,
    author=new_author,
    github_username=new_username,
    repository_url=new_repo,
    documentation_url=new_pages,
)
CONFIG_PATH.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

text_suffixes = {
    ".md", ".cff", ".html", ".yml", ".yaml", ".toml", ".txt",
    ".json", ".py", ".ts", ".tsx", ".css", ".bat", ".sh", ".svg",
}
skip_parts = {".git", ".venv", "venv", "node_modules", "dist", "__pycache__", ".pytest_cache"}
updated = 0

for path in ROOT.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in text_suffixes:
        continue
    if any(part in skip_parts for part in path.parts):
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue

    original = text
    text = text.replace(old_repo, new_repo).replace(old_pages, new_pages)
    if old_name != new_name:
        text = text.replace(old_name, new_name)

    # Update author metadata/copyright fields only; do not globally replace a
    # handle that may also appear in repository URLs.
    text = text.replace(f'author": "{old_author}"', f'author": "{new_author}"')
    text = text.replace(f'name: "{old_author}"', f'name: "{new_author}"')
    text = text.replace(f'name = "{old_author}"', f'name = "{new_author}"')
    text = text.replace(f'family-names: "{old_author}"', f'family-names: "{new_author}"')
    text = text.replace(f"Copyright 2026 {old_author}", f"Copyright 2026 {new_author}")
    text = text.replace(f"© 2026 {old_author}", f"© 2026 {new_author}")
    text = text.replace(f"@{old_author}", f"@{new_author}")

    if text != original:
        path.write_text(text, encoding="utf-8")
        updated += 1

print(f"Updated project identity in {updated} text files.")
print(f"Project: {new_name}")
print(f"Author: {new_author}")
print(f"Repository: {new_repo}")
print(f"Documentation: {new_pages}")
print("Review changes before committing.")
