@echo off
cd /d "%~dp0"

set "VENV_PY=.venv\Scripts\python.exe"
if not exist "%VENV_PY%" (
    echo Virtual environment not found. Running setup.ps1...
    powershell -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
)

if not exist "data\orders.json" (
    echo Initializing demo data...
    "%VENV_PY%" reset_data.py
)

echo Starting Streamlit at http://localhost:3009 ...
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:3009"
"%VENV_PY%" -m streamlit run app.py --server.port 3009 --server.headless true

if errorlevel 1 (
    echo.
    echo Streamlit exited with an error.
    pause
)
