@echo off
title Unified Phishing & Threat Detection System
cls
echo ======================================================================
echo    UNIFIED PHISHING & EMAIL SPAM THREAT DETECTION SYSTEM
echo    Launching services via PowerShell orchestrator...
echo ======================================================================
echo.

powershell -ExecutionPolicy Bypass -NoProfile -File "%~dp0start.ps1"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [!] Launcher encountered an error. Press any key to exit.
    pause >nul
)

