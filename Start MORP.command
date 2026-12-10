#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ONECLICK-COMMAND-V100-0001
set -uo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  fi
done

if [[ -z "$PYTHON_BIN" ]]; then
  echo "MORP requires Python 3.10 or newer. Install it from https://www.python.org/downloads/."
  read -r -p "Press Enter to close..." _
  exit 2
fi

"$PYTHON_BIN" "$ROOT_DIR/src/metaheuristic_lab/launcher.py" "$@"
STATUS=$?
if [[ $STATUS -ne 0 ]]; then
  read -r -p "MORP did not start. Press Enter to close..." _
fi
exit "$STATUS"
