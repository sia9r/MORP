#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  "$ROOT_DIR/.venv/bin/python" -m metaheuristic_lab.stop
else
  python3 -m metaheuristic_lab.stop
fi
read -r -p "Press Enter to close..." _
