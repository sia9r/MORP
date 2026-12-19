@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0scripts\run_pysoa_reproduction.py" %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>nul
if not errorlevel 1 (
  python "%~dp0scripts\run_pysoa_reproduction.py" %*
  exit /b %ERRORLEVEL%
)
echo MORP requires Python 3.10 or newer.
echo Install Python from https://www.python.org/downloads/ and try again.
pause
exit /b 2
