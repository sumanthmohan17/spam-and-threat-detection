<#
.SYNOPSIS
  Unified Phishing & Email Spam Threat Detection System - Environment Setup
  Installs all Python dependencies and npm packages cleanly.
#>

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   SETTING UP DEPENDENCIES FOR SPAM & THREAT DETECTION SYSTEM" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Python Venv Setup
Write-Host "[1/2] Setting up Python Virtual Environment..." -ForegroundColor Cyan
$pythonExe = Join-Path $root "venv\Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    Write-Host "  -> Creating venv at .\venv..." -ForegroundColor Cyan
    python -m venv "$root\venv"
}

Write-Host "  -> Upgrading pip..." -ForegroundColor Cyan
& "$pythonExe" -m pip install --upgrade pip

Write-Host "  -> Installing Python packages from requirements.txt..." -ForegroundColor Cyan
& "$pythonExe" -m pip install -r "$root\requirements.txt"
Write-Host "[OK] Python environment is fully configured." -ForegroundColor Green
Write-Host ""

# 2. Frontend Node Packages Setup
Write-Host "[2/2] Setting up React / Vite Frontend Dependencies..." -ForegroundColor Cyan
Push-Location "$root\frontend"
npm install
Pop-Location
Write-Host "[OK] Frontend npm packages installed." -ForegroundColor Green
Write-Host ""

Write-Host "======================================================================" -ForegroundColor Green
Write-Host "   SETUP COMPLETE! YOU CAN NOW RUN:" -ForegroundColor Yellow
Write-Host "     .\start.ps1       (or double click start.bat)" -ForegroundColor Cyan
Write-Host "     npm start         (from project root)" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Green

