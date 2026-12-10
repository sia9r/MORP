<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CROSS-PLATFORM-LAUNCHER-V101-0001
-->

# Cross-platform one-click launcher

MORP includes one-click entry points for Windows, macOS and Linux. Each entry point calls the same Python launcher in `src/metaheuristic_lab/launcher.py`.

| Platform | Entry point |
|---|---|
| Windows | `Start MORP.bat` |
| macOS | `Start MORP.command` |
| Linux | `start_morp.sh` |

## System requirements

- Python 3.10 or newer
- Node.js 20 or newer (npm is included with Node.js)
- A working internet connection for the first dependency installation

The launcher does not install system-level Python or Node.js. Install those prerequisites first.

## First launch

Double-click the platform launcher, or run the equivalent command from the project root:

```bash
python src/metaheuristic_lab/launcher.py
```

The launcher then:

1. Creates the project-local `.venv` if it does not exist.
2. Re-enters itself using that isolated Python interpreter.
3. Installs the MORP project and runtime dependencies with `pip install -e .` when the Python project manifest changes.
4. Installs frontend dependencies with `npm install` when the frontend manifest changes or required packages are missing.
5. Starts FastAPI and Vite in separate process groups.
6. Waits for the API health endpoint and frontend URL before opening the browser.
7. Stops both process trees when the launcher is interrupted or a service exits.

The install fingerprints are stored inside `.venv` and `apps/web/node_modules`; neither is included in release ZIPs. Optional extras such as `.[cec]`, `.[signing]` and `.[dev]` are not installed by the launcher.

## Subsequent launches

Double-click the same launcher again. Existing environments are reused. If `pyproject.toml`, `apps/web/package.json` or `apps/web/package-lock.json` changes, the corresponding dependencies are installed or refreshed.

## Addresses and shutdown

- Web interface: <http://127.0.0.1:5173>
- API documentation: <http://127.0.0.1:8000/docs>
- API health: <http://127.0.0.1:8000/api/v1/health>

Keep the launcher window open while using MORP. Press `Ctrl+C` in that window to stop both services. The launcher terminates child process trees, including the npm/Vite process on Windows.

For manual development, activate `.venv`, install `python -m pip install -e ".[dev]"`, run `npm install` in `apps/web`, and then use `python -m metaheuristic_lab`.
