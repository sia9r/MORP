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

The full research run also has a separate cross-platform menu launcher: `Run PySOA Reproduction.bat`, `Run PySOA Reproduction.command`, or `run_pysoa_reproduction.sh`. It is deliberately separate from starting the MORP web application because the full article matrix is a long-running compute job.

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
4. Checks for the separate OPFUNU-core CEC provider. On first launch, the launcher explains its source and GPL-3.0-only license and offers to install it into MORP's private `.venv`; press Enter to accept or type `n` to start without provider-backed CEC functions.
5. Installs frontend dependencies with `npm install` when the frontend manifest changes or required packages are missing.
6. Starts FastAPI and Vite in separate process groups.
7. Waits for the API health endpoint and frontend URL before opening the browser.
8. Stops both process trees when the launcher is interrupted or a service exits.

The install fingerprints are stored inside `.venv` and `apps/web/node_modules`; neither is included in release ZIPs. The launcher offers the CEC extra separately because OPFUNU-core is a GPL-3.0-only third-party package and is not bundled with MORP. The signing and development extras remain manual opt-ins.

## Subsequent launches

Double-click the same launcher again. Existing environments are reused. If `pyproject.toml`, `apps/web/package.json` or `apps/web/package-lock.json` changes, the corresponding dependencies are installed or refreshed.

## Addresses and shutdown

- Web interface: <http://127.0.0.1:5173>
- API documentation: <http://127.0.0.1:8000/docs>
- API health: <http://127.0.0.1:8000/api/v1/health>

Keep the launcher window open while using MORP. Press `Ctrl+C` in that window to stop both services. The launcher terminates child process trees, including the npm/Vite process on Windows.

For manual development, activate `.venv`, install `python -m pip install -e ".[dev]"`, run `npm install` in `apps/web`, and then use `python -m metaheuristic_lab`.
