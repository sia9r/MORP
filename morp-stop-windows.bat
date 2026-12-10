@echo off
rem SPDX-FileCopyrightText: 2026 sia9r
rem SPDX-License-Identifier: Apache-2.0
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m metaheuristic_lab.stop
) else (
  where py >nul 2>nul
  if not errorlevel 1 (py -3 -m metaheuristic_lab.stop) else (python -m metaheuristic_lab.stop)
)
pause
