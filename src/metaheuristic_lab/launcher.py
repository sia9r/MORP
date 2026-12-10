# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-7F1BF1C91F001370

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.metadata
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MIN_PYTHON = (3, 10)
MIN_NODE_MAJOR = 20
CEC_PROVIDER_DISTRIBUTION = "opfunu-core"
CEC_PROVIDER_VERSION = "2026.0"


def _venv_python(project_root: Path = PROJECT_ROOT, *, windows: bool | None = None) -> Path:
    is_windows = os.name == "nt" if windows is None else windows
    if is_windows:
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def _is_project_venv(project_root: Path = PROJECT_ROOT) -> bool:
    try:
        return Path(sys.prefix).resolve() == (project_root / ".venv").resolve()
    except OSError:
        return False


def _python_fingerprint(project_root: Path = PROJECT_ROOT) -> str:
    digest = hashlib.sha256()
    pyproject = project_root / "pyproject.toml"
    digest.update(pyproject.read_bytes() if pyproject.is_file() else b"missing-pyproject")
    digest.update(f"|{sys.version_info.major}.{sys.version_info.minor}".encode("ascii"))
    return digest.hexdigest()


def _frontend_fingerprint(web_dir: Path) -> str:
    digest = hashlib.sha256()
    for filename in ("package.json", "package-lock.json"):
        path = web_dir / filename
        digest.update(filename.encode("utf-8"))
        digest.update(path.read_bytes() if path.is_file() else b"<missing>")
    return digest.hexdigest()


def _frontend_dependencies_ready(web_dir: Path) -> bool:
    modules = web_dir / "node_modules"
    required = (
        modules / "vite" / "package.json",
        modules / "typescript" / "package.json",
        modules / "react" / "package.json",
        modules / "@types" / "react" / "index.d.ts",
        modules / "@types" / "react-dom" / "index.d.ts",
    )
    marker = modules / ".morp-install-fingerprint"
    if not all(path.is_file() for path in required) or not marker.is_file():
        return False
    try:
        return marker.read_text(encoding="utf-8").strip() == _frontend_fingerprint(web_dir)
    except OSError:
        return False


def _find_npm() -> str | None:
    return shutil.which("npm") or shutil.which("npm.cmd")


def _npm_command(npm_args: list[str], *, windows: bool | None = None) -> list[str]:
    is_windows = os.name == "nt" if windows is None else windows
    if is_windows:
        # npm is a .cmd shim on Windows and must be started through cmd.exe.
        return ["cmd.exe", "/d", "/c", "npm", *npm_args]
    npm = _find_npm()
    return [npm or "npm", *npm_args]


def _node_major() -> int | None:
    node = shutil.which("node")
    if not node:
        return None
    try:
        completed = subprocess.run(
            [node, "--version"], capture_output=True, text=True, timeout=5, check=True
        )
        version = completed.stdout.strip().lstrip("v")
        return int(version.split(".", 1)[0])
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _ensure_python_environment(project_root: Path = PROJECT_ROOT) -> int | None:
    """Create and prepare the project venv, then re-enter this launcher inside it."""
    if sys.version_info < MIN_PYTHON:
        print(
            f"MORP requires Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer. "
            f"Detected {sys.version_info.major}.{sys.version_info.minor}.",
            file=sys.stderr,
        )
        print("Install a supported Python version from https://www.python.org/downloads/.")
        return 2

    venv_dir = project_root / ".venv"
    venv_python = _venv_python(project_root)
    if not venv_python.is_file():
        print("[1/3] Creating the MORP Python environment (.venv)...")
        try:
            subprocess.run(
                [sys.executable, "-m", "venv", str(venv_dir)],
                cwd=project_root,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"Could not create the Python environment: {exc}", file=sys.stderr)
            return 2

    if not _is_project_venv(project_root):
        print("Switching to MORP's isolated Python environment...")
        command = [str(venv_python), str(Path(__file__).resolve()), *sys.argv[1:]]
        try:
            return subprocess.run(command, cwd=project_root, check=False).returncode
        except OSError as exc:
            print(f"Could not start MORP's Python environment: {exc}", file=sys.stderr)
            return 2

    marker = venv_dir / ".morp-python-install-fingerprint"
    fingerprint = _python_fingerprint(project_root)
    try:
        installed_fingerprint = marker.read_text(encoding="utf-8").strip()
    except OSError:
        installed_fingerprint = ""

    if installed_fingerprint != fingerprint:
        print("[2/3] Installing MORP and its Python runtime dependencies...")
        try:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-e", "."],
                cwd=project_root,
                check=True,
            )
            marker.write_text(fingerprint + "\n", encoding="utf-8")
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"Python dependency installation failed: {exc}", file=sys.stderr)
            print("Check your internet connection and try launching MORP again.")
            return 2
    return None


def _ensure_frontend_dependencies(web_dir: Path) -> int:
    if _frontend_dependencies_ready(web_dir):
        print("[3/3] Frontend dependencies are ready.")
        return 0

    print("[3/3] Installing or updating MORP frontend dependencies (npm install)...")
    try:
        completed = subprocess.run(
            _npm_command(["install"]),
            cwd=web_dir,
            check=False,
        )
    except OSError as exc:
        print(f"Could not run npm install: {exc}", file=sys.stderr)
        return 2

    if completed.returncode != 0:
        print("Frontend dependency installation failed. See the npm output above.", file=sys.stderr)
        return completed.returncode or 2

    modules = web_dir / "node_modules"
    try:
        (modules / ".morp-install-fingerprint").write_text(
            _frontend_fingerprint(web_dir) + "\n", encoding="utf-8"
        )
    except OSError as exc:
        print(f"Could not save the frontend setup marker: {exc}", file=sys.stderr)
        return 2

    if not _frontend_dependencies_ready(web_dir):
        print(
            "npm completed, but required frontend packages are still missing. "
            "Check apps/web/package.json and the npm output.",
            file=sys.stderr,
        )
        return 2
    return 0



def _cec_provider_ready() -> bool:
    """Return true only when the pinned OPFUNU-core provider is importable."""
    try:
        installed_version = importlib.metadata.version(CEC_PROVIDER_DISTRIBUTION)
        importlib.import_module("opfunu")
        return installed_version == CEC_PROVIDER_VERSION
    except (ImportError, importlib.metadata.PackageNotFoundError):
        return False


def _ensure_cec_provider(*, skip_install: bool = False) -> int:
    """Offer the third-party GPL provider on first run; keep the MORP core independent."""
    if _cec_provider_ready():
        print(f"CEC provider ready: {CEC_PROVIDER_DISTRIBUTION} {CEC_PROVIDER_VERSION}.")
        return 0

    if skip_install:
        print("CEC provider installation skipped by command-line option.")
        return 0

    print("\nMORP can enable its CEC benchmark catalog by installing OPFUNU-core.")
    print(f"  Package: {CEC_PROVIDER_DISTRIBUTION}=={CEC_PROVIDER_VERSION}")
    print("  Source:  https://pypi.org/project/opfunu-core/")
    print("  License: GPL-3.0-only (third-party; not bundled in the MORP source archive)")
    print("  Coverage: provider-documented CEC years 2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021 and 2022.")
    print("  MORP currently adapts compatible continuous, single-objective functions; this is not every CEC track.")

    if not sys.stdin.isatty():
        print("CEC provider not installed because this launch has no interactive terminal.")
        print("Run MORP again from its launcher to approve the one-time provider installation.")
        return 0

    try:
        answer = input("Install the CEC provider now? [Y/n]: ").strip().casefold()
    except EOFError:
        answer = "n"
    if answer in {"n", "no"}:
        print("CEC provider installation declined. MORP will start without provider-backed CEC functions.")
        return 0

    print("Installing the CEC provider into MORP's isolated Python environment...")
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", ".[cec]"],
            cwd=PROJECT_ROOT,
            check=False,
        )
    except OSError as exc:
        print(f"Could not run the CEC provider installation: {exc}", file=sys.stderr)
        print("MORP will continue without provider-backed CEC functions.", file=sys.stderr)
        return 0

    if completed.returncode != 0:
        print("CEC provider installation failed. MORP will continue; provider-backed CEC functions remain unavailable.", file=sys.stderr)
        return 0
    if not _cec_provider_ready():
        print("The CEC provider package was installed but could not be imported or its version did not match. MORP will continue without it.", file=sys.stderr)
        return 0
    print("CEC provider installed and verified.")
    return 0

def _wait_for_url(url: str, process: subprocess.Popen, timeout: float = 45.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if 200 <= response.status < 500:
                    return True
        except (OSError, urllib.error.URLError):
            time.sleep(0.25)
    return False


def _process_group_options() -> dict:
    if os.name == "nt":
        return {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    return {"start_new_session": True}


def _stop_process_tree(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return

    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            capture_output=True,
            check=False,
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="morp",
        description="One-click launcher for the MORP local web application.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Local bind address (default: 127.0.0.1)")
    parser.add_argument("--api-port", type=int, default=8000)
    parser.add_argument("--web-port", type=int, default=5173)
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser window")
    parser.add_argument("--skip-cec-install", action="store_true", help="Skip the optional third-party CEC provider installation prompt")
    args = parser.parse_args()

    web_dir = PROJECT_ROOT / "apps" / "web"
    if not (web_dir / "package.json").is_file():
        print("MORP frontend files were not found. Start the launcher from a complete MORP source release.")
        return 2

    npm = _find_npm()
    node_major = _node_major()
    if npm is None or node_major is None or node_major < MIN_NODE_MAJOR:
        print(f"MORP requires Node.js {MIN_NODE_MAJOR}+ and npm to run its local web interface.")
        print("Install Node.js from https://nodejs.org/ and then double-click the launcher again.")
        return 2

    python_setup_result = _ensure_python_environment()
    if python_setup_result is not None:
        return python_setup_result

    cec_setup_result = _ensure_cec_provider(skip_install=args.skip_cec_install)
    if cec_setup_result != 0:
        return cec_setup_result

    frontend_setup_result = _ensure_frontend_dependencies(web_dir)
    if frontend_setup_result != 0:
        return frontend_setup_result

    api_url = f"http://{args.host}:{args.api_port}"
    web_url = f"http://{args.host}:{args.web_port}"
    python_exe = sys.executable
    api_command = [
        python_exe,
        "-m",
        "uvicorn",
        "metaheuristic_lab.api:app",
        "--host",
        args.host,
        "--port",
        str(args.api_port),
    ]
    npm_args = [
        "run",
        "dev",
        "--",
        "--host",
        args.host,
        "--port",
        str(args.web_port),
        "--strictPort",
    ]
    web_command = _npm_command(npm_args)
    web_environment = os.environ.copy()
    web_environment["MORP_API_URL"] = api_url

    processes: list[subprocess.Popen] = []
    try:
        print(f"\nStarting MORP API at {api_url} ...")
        api_process = subprocess.Popen(
            api_command,
            cwd=PROJECT_ROOT,
            **_process_group_options(),
        )
        processes.append(api_process)

        print(f"Starting MORP web interface at {web_url} ...")
        web_process = subprocess.Popen(
            web_command,
            cwd=web_dir,
            env=web_environment,
            **_process_group_options(),
        )
        processes.append(web_process)
        runtime_dir = PROJECT_ROOT / ".morp_runtime"
        runtime_dir.mkdir(parents=True, exist_ok=True)
        pid_file = runtime_dir / "processes.json"
        pid_file.write_text(
            __import__("json").dumps({"pids": [api_process.pid, web_process.pid], "created_at": time.time()}, indent=2),
            encoding="utf-8",
        )

        if not _wait_for_url(f"{api_url}/api/v1/health", api_process):
            raise RuntimeError("The MORP API did not become ready. Check the API output above.")
        if not _wait_for_url(web_url, web_process):
            raise RuntimeError("The MORP web interface did not become ready. Check the frontend output above.")

        print("\nMORP is ready.")
        print(f"Web interface: {web_url}")
        print(f"API docs:      {api_url}/docs")
        print("Press Ctrl+C in this window to stop MORP.\n")
        if not args.no_browser:
            webbrowser.open(web_url)

        while True:
            if api_process.poll() is not None:
                raise RuntimeError("The MORP API process stopped.")
            if web_process.poll() is not None:
                raise RuntimeError("The MORP web process stopped.")
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nStopping MORP...")
        return_code = 0
    except RuntimeError as exc:
        print(f"\n{exc}", file=sys.stderr)
        return_code = 1
    except OSError as exc:
        print(f"\nCould not start a MORP service: {exc}", file=sys.stderr)
        return_code = 1
    finally:
        for process in reversed(processes):
            _stop_process_tree(process)
        try:
            (PROJECT_ROOT / ".morp_runtime" / "processes.json").unlink(missing_ok=True)
        except OSError:
            pass

    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
