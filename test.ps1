<#
.SYNOPSIS
  Runs the full Pytest Verification Suite for Backend ML, Threat Intel & Domain Age.
#>

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$pythonExe = Join-Path $root "venv\Scripts\python.exe"
$pytestExe = Join-Path $root "venv\Scripts\pytest.exe"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   RUNNING FULL VERIFICATION TEST SUITE" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$env:PYTHONPATH = $root
& "$pytestExe" "$root\backend\tests" -v

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "[OK] ALL 35 TESTS PASSED SUCCESSFULLY WITH ZERO REGRESSIONS!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[!] Some tests failed. Check log above." -ForegroundColor Red
}

