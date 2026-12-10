@echo off
rem SPDX-FileCopyrightText: 2026 sia9r
rem SPDX-License-Identifier: Apache-2.0
rem MORP-Project: MORP
rem MORP-File-ID: MORP-FILE-ONECLICK-BAT-V100-0001
setlocal
cd /d "%~dp0"

set "PYTHON_CMD="
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
    if not errorlevel 1 set "PYTHON_CMD=py -3"
)

if not defined PYTHON_CMD (
    where python >nul 2>nul
    if not errorlevel 1 (
        python -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
        if not errorlevel 1 set "PYTHON_CMD=python"
    )
)

if not defined PYTHON_CMD goto missing_python

%PYTHON_CMD% "%~dp0src\metaheuristic_lab\launcher.py" %*
set "MORP_EXIT_CODE=%ERRORLEVEL%"
if not "%MORP_EXIT_CODE%"=="0" (
    echo.
    echo MORP could not start. Review the messages above.
    pause
)
exit /b %MORP_EXIT_CODE%

:missing_python
echo MORP requires Python 3.10 or newer.
echo Install Python from https://www.python.org/downloads/ and enable the Python launcher or PATH option.
pause
exit /b 2
