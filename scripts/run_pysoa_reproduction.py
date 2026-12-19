# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP

"""Bootstrap and run the PySOA reproduction workflow without requiring Node.js."""

from __future__ import annotations

import argparse
import importlib.metadata
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_PYTHON = (3, 10)
CEC_DIST = "opfunu-core"
CEC_VERSION = "2026.0"


def venv_python() -> Path:
    if os.name == "nt":
        return ROOT / ".venv" / "Scripts" / "python.exe"
    return ROOT / ".venv" / "bin" / "python"


def run(command: list[str], *, cwd: Path = ROOT) -> int:
    print("+", " ".join(str(x) for x in command), flush=True)
    return subprocess.run(command, cwd=cwd, check=False).returncode


def provider_ready(python: Path) -> bool:
    code = (
        "import importlib.metadata, opfunu; "
        f"assert importlib.metadata.version('{CEC_DIST}') == '{CEC_VERSION}'; "
        "print('CEC provider ready:', opfunu.__file__)"
    )
    return subprocess.run(
        [str(python), "-c", code], cwd=ROOT, capture_output=True, text=True
    ).returncode == 0


def ensure_environment(*, install_cec: bool) -> Path:
    if sys.version_info < MIN_PYTHON:
        raise RuntimeError("MORP requires Python 3.10 or newer.")

    python = venv_python()
    if not python.is_file():
        print("[1/3] Creating isolated MORP environment (.venv)...")
        code = run([sys.executable, "-m", "venv", str(ROOT / ".venv")])
        if code:
            raise RuntimeError("Could not create the MORP virtual environment.")
    python = venv_python()

    print("[2/3] Installing MORP and required Python dependencies...")
    requirement = ".[cec]" if install_cec else "."
    code = run([str(python), "-m", "pip", "install", "-e", requirement])
    if code:
        raise RuntimeError("Python dependency installation failed.")

    if install_cec and not provider_ready(python):
        raise RuntimeError(
            "CEC provider installation did not complete or the pinned version "
            f"{CEC_VERSION} could not be imported."
        )
    return python


def cec_preflight(python: Path) -> None:
    print("[3/3] Auditing the CEC provider before the full experiment...")
    output = ROOT / "results" / "preflight_cec"
    code = run([
        str(python), "-m", "metaheuristic_lab.benchmarks.pysoa_cec_audit",
        "--output-dir", str(output),
    ])
    report_path = output / "pysoa_cec_audit.json"
    if not report_path.is_file():
        raise RuntimeError("CEC preflight did not produce its audit report.")
    import json
    report = json.loads(report_path.read_text(encoding="utf-8"))
    summary = report.get("summary", {})
    if summary.get("loaded_function_instances") != 126 or summary.get("failed", 0):
        raise RuntimeError(
            "CEC preflight did not load all 126 expected function instances "
            "without failures. Inspect results/preflight_cec/ before running "
            "the full paper matrix."
        )
    print(
        "CEC preflight loaded all 126 function instances; "
        f"passed={summary.get('passed', 0)}, partial={summary.get('partial', 0)}."
    )
    if report.get("status") == "partial":
        print(
            "WARNING: provider integration is partial (e.g. missing independent "
            "optimum-vector checks). This is not official MATLAB/C++ parity."
        )


def run_menu(python: Path, args: argparse.Namespace) -> int:
    module = [str(python), "-m", "metaheuristic_lab.research.pysoa_reproduction"]
    if args.plan:
        return run(module + ["--plan-only"])
    if args.smoke:
        smoke_output = ROOT / "results" / "pysoa_reproduction_smoke"
        return run(module + [
            "--suite", "classical", "--smoke",
            "--output-dir", str(smoke_output),
        ])
    if args.cec_audit:
        output = ROOT / "results" / "preflight_cec"
        return run([
            str(python), "-m", "metaheuristic_lab.benchmarks.pysoa_cec_audit",
            "--output-dir", str(output),
        ])

    while True:
        print("\nMORP — PySOA Reproduction")
        print("1. Quick smoke test (Classical, 2 runs, 300 NFE)")
        print("2. Full paper protocol (all suites, 30 runs, 15,000 NFE)")
        print("3. CEC provider audit only")
        print("4. Show full execution plan")
        print("0. Exit")
        choice = input("Select: ").strip()
        if choice == "0":
            return 0
        if choice == "1":
            smoke_output = ROOT / "results" / "pysoa_reproduction_smoke"
            return run(module + [
                "--suite", "classical", "--smoke",
                "--output-dir", str(smoke_output),
            ])
        if choice == "2":
            if not provider_ready(python):
                print(
                    "The CEC provider is not installed. Run this launcher again "
                    "and accept the one-time provider setup."
                )
                return 2
            cec_preflight(python)
            full_output = ROOT / "results" / "pysoa_reproduction_full"
            return run(module + [
                "--suite", "all",
                "--output-dir", str(full_output),
            ])
        if choice == "3":
            return run_menu(python, argparse.Namespace(plan=False, smoke=False, cec_audit=True))
        if choice == "4":
            return run(module + ["--plan-only"])
        print("Invalid choice.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--cec-audit", action="store_true")
    parser.add_argument(
        "--skip-cec-provider",
        action="store_true",
        help="Install only MORP core; CEC suites and the full all-suite run will remain unavailable.",
    )
    args = parser.parse_args()

    try:
        python = venv_python()
        needs_provider = not (args.skip_cec_provider or args.plan or args.smoke)
        if not python.is_file():
            python = ensure_environment(install_cec=needs_provider)
        elif needs_provider and not provider_ready(python):
            print(
                "\nCEC provider: opfunu-core==2026.0\n"
                "License: GPL-3.0-only (separate third-party dependency)\n"
                "It is not bundled inside MORP. The installer will place it "
                "inside MORP's private .venv.\n"
                "Press Enter to install it, or type n to install MORP core only."
            )
            answer = input("Install CEC provider? [Enter=yes / n=no]: ").strip().casefold()
            python = ensure_environment(install_cec=answer not in {"n", "no"})
        elif args.skip_cec_provider or args.plan or args.smoke:
            python = ensure_environment(install_cec=False)
        else:
            print("CEC provider is already installed in MORP's private environment.")
            code = run([str(python), "-m", "pip", "install", "-e", "."])
            if code:
                raise RuntimeError("MORP environment refresh failed.")

        if args.cec_audit and not provider_ready(python):
            raise RuntimeError("CEC provider is not installed.")
        if args.cec_audit:
            return run_menu(python, args)
        return run_menu(python, args)
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"\nMORP reproduction setup failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
