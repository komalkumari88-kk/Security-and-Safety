$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "Virtual environment not found. Running setup.ps1 first..." -ForegroundColor Yellow
    & (Join-Path $ProjectRoot "setup.ps1")
}

$OrdersFile = Join-Path $ProjectRoot "data\orders.json"
if (-not (Test-Path $OrdersFile)) {
    Write-Host "Initializing demo data..." -ForegroundColor Yellow
    & $VenvPython reset_data.py
}

Write-Host "Starting Streamlit on http://localhost:3009 ..." -ForegroundColor Cyan
& $VenvPython -m streamlit run app.py --server.port 3009
