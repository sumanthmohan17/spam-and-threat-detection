@echo off
title Setup Dependencies - Threat Detection System
cls
echo ======================================================================
echo    SETTING UP DEPENDENCIES (PYTHON + NODE.JS)
echo ======================================================================
echo.

powershell -ExecutionPolicy Bypass -NoProfile -File "%~dp0setup.ps1"

echo.
echo Press any key to exit.
pause >nul

