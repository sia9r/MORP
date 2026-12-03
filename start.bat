@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%"

if not exist ".venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  py -3.10 -m venv .venv
  if errorlevel 1 py -m venv .venv
  if errorlevel 1 (
    echo Could not create virtual environment. Check your Python installation.
    pause
    exit /b 1
  )
)

echo Installing Python dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -e ".[dev]"
if errorlevel 1 (
  echo Python dependency installation failed.
  pause
  exit /b 1
)

echo Installing frontend dependencies...
pushd "%ROOT%apps\web"
call npm install
if errorlevel 1 (
  popd
  echo Node.js 20 or newer is required. Install Node.js and retry.
  pause
  exit /b 1
)
popd

echo Starting MORP local API and web interface...
start "MORP API" powershell -NoExit -Command "Set-Location -LiteralPath '%ROOT%'; & '%ROOT%.venv\Scripts\python.exe' -m uvicorn metaheuristic_lab.api:app --reload --port 8000"
start "MORP Web" powershell -NoExit -Command "Set-Location -LiteralPath '%ROOT%apps\web'; npm run dev"
timeout /t 3 >nul
start "" "http://127.0.0.1:5173"
echo Keep the API and Web terminal windows open while using the application.
