#!/bin/sh
set -eu
cd "$(dirname "$0")"
PYTHON=".venv/bin/python"
if [ ! -x "$PYTHON" ]; then
  echo "MORP Python environment was not found."
  echo "First run ./start_morp.sh and accept the optional CEC provider installation."
  exit 2
fi
exec "$PYTHON" -m metaheuristic_lab.research.pysoa_reproduction "$@"
