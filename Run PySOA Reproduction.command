#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/run_pysoa_reproduction.py "$@"
elif command -v python >/dev/null 2>&1; then
  python scripts/run_pysoa_reproduction.py "$@"
else
  echo "MORP requires Python 3.10 or newer."
  read -r -p "Press Enter to close..." _
  exit 2
fi
read -r -p "Press Enter to close..." _
