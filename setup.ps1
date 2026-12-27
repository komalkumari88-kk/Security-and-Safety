$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "=== Asha's Bazaar (bazaardesk) - Security & Safety Lab Setup ===" -ForegroundColor Cyan

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[1/4] Creating virtual environment (.venv)..." -ForegroundColor Yellow
    python -m venv .venv
} else {
    Write-Host "[1/4] Virtual environment (.venv) already exists." -ForegroundColor Green
}

Write-Host "[2/4] Installing dependencies from requirements.txt..." -ForegroundColor Yellow
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r requirements.txt

$EnvFile = Join-Path $ProjectRoot ".env"
if (-not (Test-Path $EnvFile)) {
    Write-Host "[3/4] Creating template .env file..." -ForegroundColor Yellow
    "ANTHROPIC_API_KEY=" | Out-File -FilePath $EnvFile -Encoding utf8
    Write-Host "      Added .env template. Add your ANTHROPIC_API_KEY for live Claude demos." -ForegroundColor DarkGray
} else {
    Write-Host "[3/4] .env file already exists (kept unchanged)." -ForegroundColor Green
}

Write-Host "[4/4] Resetting demo data (python reset_data.py)..." -ForegroundColor Yellow
& $VenvPython reset_data.py

Write-Host "`nSetup complete!" -ForegroundColor Green
Write-Host "Run the Streamlit UI on http://localhost:3009 with:" -ForegroundColor Cyan
Write-Host "  .\run_app.bat  (or .\run_app.ps1)" -ForegroundColor White
