<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-74EBCB8C81A7D7AB
-->

# Cross-platform local launcher

MORP v0.5.0 provides one Python launcher for Windows, macOS and Linux:

```bash
python -m metaheuristic_lab
```

After installing the project in editable mode, the equivalent console command is:

```bash
morp
```

The launcher:
- locates the checked-out MORP source tree;
- verifies Node.js 20+ and npm are available;
- checks that frontend dependencies have been installed;
- starts the FastAPI backend and Vite frontend as child processes;
- checks both local endpoints before opening the browser;
- stops both child processes when the user presses Ctrl+C.

It does not rely on `.bat`, `.command`, or `.sh` launch scripts.

## One-time setup

Requirements:
- Python 3.10+
- Node.js 20+ (npm is included)
- Git (recommended)

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it using the command for the current shell:

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
.venv\Scripts\activate.bat
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install MORP and the development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Install the frontend dependencies once:

```bash
cd apps/web
npm install
cd ../..
```

## Every subsequent launch

From the MORP repository root, on all supported operating systems:

```bash
python -m metaheuristic_lab
```

Or:

```bash
morp
```

Open:
- Web application: http://127.0.0.1:5173
- API documentation: http://127.0.0.1:8000/docs

Press Ctrl+C in the launcher terminal to stop both local services.

## Important scope

The web application is local-first and browser-based; it is not a native desktop executable. Python and Node.js are runtime prerequisites in this release. The launcher removes operating-system-specific startup scripts, but does not remove those runtime requirements.

The local user parameter profiles are stored in `configs/user_algorithm_profiles.json`, which is ignored by Git by default. Experiment outputs are stored under `results/`.


## Upgrading an existing GitHub repository from v0.4.x

Uploading a newer ZIP through the GitHub web interface replaces files with matching paths and adds new files, but it does **not** automatically delete files that are absent from the ZIP.

When upgrading the existing repository:
1. Upload the contents of the new MORP archive to the existing `main` branch.
2. Commit the updated files.
3. If the old `start.bat` and `start.sh` files are still present in GitHub, delete those two legacy launch scripts manually.
4. Keep `src/metaheuristic_lab/launcher.py` and `src/metaheuristic_lab/__main__.py`; they provide the shared Python launcher.
5. Create the `v0.5.0` GitHub Release only after the repository upload is complete.
