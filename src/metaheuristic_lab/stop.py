# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
"""Stop only the MORP child process groups recorded by the local launcher."""
from __future__ import annotations

import json
import os
import signal
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PID_FILE = ROOT / ".morp_runtime" / "processes.json"


def main() -> int:
    if not PID_FILE.is_file():
        print("No active MORP process record was found. If MORP is running in a terminal, press Ctrl+C there.")
        return 0
    try:
        record = json.loads(PID_FILE.read_text(encoding="utf-8"))
        pids = [int(value) for value in record.get("pids", []) if int(value) > 1]
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(f"Could not read the MORP process record: {exc}")
        return 2
    for pid in reversed(pids):
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
            else:
                os.killpg(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except OSError as exc:
            print(f"Could not stop recorded process group {pid}: {exc}")
    try:
        PID_FILE.unlink(missing_ok=True)
    except OSError:
        pass
    print("MORP stop signal sent to recorded API and web process groups.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
