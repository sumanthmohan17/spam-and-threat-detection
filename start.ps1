<#
.SYNOPSIS
  Unified Phishing & Email Spam Detection System - One-Click Launcher
  Starts both FastAPI Backend (port 8000) and Vite Frontend (port 5173) seamlessly.
#>

param(
    [switch]$NoBrowser,
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   UNIFIED PHISHING & EMAIL SPAM THREAT DETECTION SYSTEM" -ForegroundColor Yellow
Write-Host "   Multi-Modal Ensemble · Perceptual pHash · Groq AI · Domain Age" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# -----------------------------------------------------------------------------
# 1. Check Python & Virtual Environment
# -----------------------------------------------------------------------------
$pythonExe = Join-Path $root "venv\Scripts\python.exe"
if (-not (Test-Path $pythonExe)) {
    Write-Host "[!] Virtual environment not detected at .\venv" -ForegroundColor Yellow
    Write-Host "[*] Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv "$root\venv"
    if (-not (Test-Path $pythonExe)) {
        Write-Error "Failed to initialize Python virtual environment. Ensure Python 3.10+ is installed in PATH."
        exit 1
    }
    Write-Host "[OK] Virtual environment created successfully." -ForegroundColor Green
    
    if (-not $SkipInstall) {
        Write-Host "[*] Installing Python backend dependencies from requirements.txt..." -ForegroundColor Cyan
        & "$pythonExe" -m pip install --upgrade pip
        & "$pythonExe" -m pip install -r "$root\requirements.txt"
        Write-Host "[OK] Python dependencies installed." -ForegroundColor Green
    }
} else {
    Write-Host "[OK] Python Virtual Environment verified ($pythonExe)" -ForegroundColor Green
}

# -----------------------------------------------------------------------------
# 2. Check Node.js & Frontend node_modules
# -----------------------------------------------------------------------------
$nodeModules = Join-Path $root "frontend\node_modules"
if (-not (Test-Path $nodeModules)) {
    Write-Host "[!] Frontend node_modules not found." -ForegroundColor Yellow
    Write-Host "[*] Installing frontend npm packages..." -ForegroundColor Cyan
    Push-Location "$root\frontend"
    npm install
    Pop-Location
    Write-Host "[OK] Frontend packages installed." -ForegroundColor Green
} else {
    Write-Host "[OK] Frontend node_modules verified." -ForegroundColor Green
}

# -----------------------------------------------------------------------------
# 3. Clean Stale Port Conflicts (Ports 8000 & 5173)
# -----------------------------------------------------------------------------
Write-Host "[*] Checking for previous orphaned instances on ports 8000 and 5173..." -ForegroundColor Cyan

function Clear-PortOccupant([int]$port) {
    try {
        $conns = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
        foreach ($conn in $conns) {
            $pidToKill = $conn.OwningProcess
            if ($pidToKill -and $pidToKill -ne $PID) {
                Write-Host "  -> Terminating orphaned process $pidToKill occupying port $port..." -ForegroundColor Yellow
                Stop-Process -Id $pidToKill -Force -ErrorAction SilentlyContinue
            }
        }
    } catch {}
}

Clear-PortOccupant 8000
Clear-PortOccupant 5173
Start-Sleep -Milliseconds 600

# -----------------------------------------------------------------------------
# 4. Launch Backend (FastAPI on Port 8000)
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[*] Starting FastAPI Backend on http://localhost:8000..." -ForegroundColor Cyan

$backendPsi = New-Object System.Diagnostics.ProcessStartInfo
$backendPsi.FileName = $pythonExe
$backendPsi.Arguments = "-m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"
$backendPsi.WorkingDirectory = $root
$backendPsi.UseShellExecute = $false
$backendPsi.CreateNoWindow = $false
$backendProc = [System.Diagnostics.Process]::Start($backendPsi)

# -----------------------------------------------------------------------------
# 5. Launch Frontend (Vite on Port 5173)
# -----------------------------------------------------------------------------
Write-Host "[*] Starting Vite Frontend on http://localhost:5173..." -ForegroundColor Cyan

$frontendPsi = New-Object System.Diagnostics.ProcessStartInfo
$frontendPsi.FileName = "cmd.exe"
$frontendPsi.Arguments = "/c npx vite --port 5173 --host 0.0.0.0"
$frontendPsi.WorkingDirectory = Join-Path $root "frontend"
$frontendPsi.UseShellExecute = $false
$frontendPsi.CreateNoWindow = $false
$frontendProc = [System.Diagnostics.Process]::Start($frontendPsi)

# -----------------------------------------------------------------------------
# 6. Verify Server Health with Warm-Up Loop
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[*] Waiting for services to initialize..." -ForegroundColor Cyan

$backendReady = $false
$frontendReady = $false
$attempts = 0
$maxAttempts = 30

while ($attempts -lt $maxAttempts -and (-not ($backendReady -and $frontendReady))) {
    Start-Sleep -Seconds 1
    $attempts++

    if (-not $backendReady) {
        try {
            $res = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 2 -ErrorAction SilentlyContinue
            if ($res.status -eq "online") {
                $backendReady = $true
                Write-Host "  [OK] Backend API is Online (http://localhost:8000)" -ForegroundColor Green
            }
        } catch {}
    }

    if (-not $frontendReady) {
        try {
            $fRes = Invoke-WebRequest -Uri "http://localhost:5173" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
            if ($fRes.StatusCode -eq 200) {
                $frontendReady = $true
                Write-Host "  [OK] Frontend Dashboard is Online (http://localhost:5173)" -ForegroundColor Green
            }
        } catch {}
    }
}

Write-Host ""
if ($backendReady -and $frontendReady) {
    Write-Host "======================================================================" -ForegroundColor Green
    Write-Host "   ALL SYSTEMS LIVE & OPERATIONAL" -ForegroundColor Yellow
    Write-Host "   Frontend Dashboard:  http://localhost:5173" -ForegroundColor Cyan
    Write-Host "   Backend API Docs:    http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host "   Health Endpoint:     http://localhost:8000/api/health" -ForegroundColor Cyan
    Write-Host "======================================================================" -ForegroundColor Green
    Write-Host "Press Ctrl+C in this window at any time to shut down both servers cleanly." -ForegroundColor White
    Write-Host ""

    if (-not $NoBrowser) {
        Start-Process "http://localhost:5173"
    }
} else {
    Write-Host "[!] Warning: One or more services took longer than 30s to initialize." -ForegroundColor Yellow
    Write-Host "    Check terminal windows for backend or frontend error logs." -ForegroundColor Yellow
}

# -----------------------------------------------------------------------------
# 7. Keep Running Until User Interrupts, Then Cleanly Kill Both
# -----------------------------------------------------------------------------
try {
    while ($true) {
        if ($backendProc.HasExited -or $frontendProc.HasExited) {
            Write-Host "[!] A service terminated unexpectedly." -ForegroundColor Yellow
            break
        }
        Start-Sleep -Seconds 2
    }
} finally {
    Write-Host ""
    Write-Host "[*] Shutting down services cleanly..." -ForegroundColor Cyan
    if ($backendProc -and -not $backendProc.HasExited) {
        Stop-Process -Id $backendProc.Id -Force -ErrorAction SilentlyContinue
        Write-Host "  [OK] Backend stopped." -ForegroundColor Green
    }
    if ($frontendProc -and -not $frontendProc.HasExited) {
        Stop-Process -Id $frontendProc.Id -Force -ErrorAction SilentlyContinue
        Write-Host "  [OK] Frontend stopped." -ForegroundColor Green
    }
    Clear-PortOccupant 8000
    Clear-PortOccupant 5173
    Write-Host "[OK] All services stopped. Goodbye!" -ForegroundColor Green
}

