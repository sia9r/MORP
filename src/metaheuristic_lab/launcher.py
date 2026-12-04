# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-7F1BF1C91F001370

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _find_npm() -> str | None:
    return shutil.which("npm") or shutil.which("npm.cmd")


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


def _wait_for_url(url: str, process: subprocess.Popen, timeout: float = 25.0) -> bool:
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


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="morp",
        description="Launch the MORP local web application on Windows, macOS or Linux.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Local bind address (default: 127.0.0.1)")
    parser.add_argument("--api-port", type=int, default=8000)
    parser.add_argument("--web-port", type=int, default=5173)
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser window")
    args = parser.parse_args()

    web_dir = PROJECT_ROOT / "apps" / "web"
    if not (web_dir / "package.json").is_file():
        print("MORP frontend files were not found. Run this command from an installed MORP source checkout.")
        return 2

    npm = _find_npm()
    node_major = _node_major()
    if npm is None or node_major is None or node_major < 20:
        print("MORP requires Node.js 20+ and npm to run its local web interface.")
        print("Install Node.js 20 or newer from https://nodejs.org/ and retry.")
        return 2

    if not (web_dir / "node_modules").is_dir():
        print("Frontend dependencies are not installed yet.")
        print(f"Run: npm install   (working directory: {web_dir})")
        return 2

    api_url = f"http://{args.host}:{args.api_port}"
    web_url = f"http://{args.host}:{args.web_port}"
    python_exe = sys.executable
    api_command = [
        python_exe, "-m", "uvicorn", "metaheuristic_lab.api:app",
        "--host", args.host, "--port", str(args.api_port),
    ]
    npm_args = [
        "run", "dev", "--", "--host", args.host,
        "--port", str(args.web_port), "--strictPort",
    ]
    if os.name == "nt":
        web_command = ["cmd", "/c", npm, *npm_args]
    else:
        web_command = [npm, *npm_args]
    web_environment = os.environ.copy()
    web_environment["MORP_API_URL"] = api_url

    processes: list[subprocess.Popen] = []
    try:
        print(f"Starting MORP API at {api_url} ...")
        api_process = subprocess.Popen(api_command, cwd=PROJECT_ROOT)
        processes.append(api_process)

        print(f"Starting MORP web interface at {web_url} ...")
        web_process = subprocess.Popen(web_command, cwd=web_dir, env=web_environment)
        processes.append(web_process)

        if not _wait_for_url(f"{api_url}/api/v1/health", api_process):
            raise RuntimeError("The MORP API did not become ready. Check the API terminal output.")
        if not _wait_for_url(web_url, web_process):
            raise RuntimeError("The MORP web interface did not become ready. Check the frontend terminal output.")

        print("\nMORP is ready.")
        print(f"Web interface: {web_url}")
        print(f"API docs:      {api_url}/docs")
        print("Press Ctrl+C in this terminal to stop both services.\n")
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
    except RuntimeError as exc:
        print(f"\n{exc}", file=sys.stderr)
        return_code = 1
    else:
        return_code = 0
    finally:
        for process in reversed(processes):
            if process.poll() is None:
                process.terminate()
        for process in reversed(processes):
            if process.poll() is None:
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
    return locals().get("return_code", 0)


if __name__ == "__main__":
    raise SystemExit(main())
