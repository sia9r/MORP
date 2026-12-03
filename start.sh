#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
(cd apps/web && npm install)
(uvicorn metaheuristic_lab.api:app --reload --port 8000) &
API_PID=$!
(cd apps/web && npm run dev) &
WEB_PID=$!
trap 'kill $API_PID $WEB_PID 2>/dev/null || true' EXIT INT TERM
echo "MORP is running at http://127.0.0.1:5173"
wait
