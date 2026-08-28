@echo off
setlocal enabledelayedexpansion

title Antigravity - AI Autonomous Video Editor Launcher
color 0B

echo ================================================================
echo           ANTIGRAVITY - AI AUTONOMOUS VIDEO EDITOR
echo                "Edit Less, Create More"
echo ================================================================
echo.

:: Check if virtual environment exists and activate
if exist "venv\Scripts\activate.bat" (
    echo [*] Activating Python virtual environment (venv)...
    call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    echo [*] Activating Python virtual environment (.venv)...
    call .venv\Scripts\activate.bat
)

:: Verify Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not found in system PATH.
    echo Please install Python 3.11 or higher from https://python.org
    echo.
    pause
    exit /b 1
)

echo [*] Starting Antigravity Application (Backend + Web UI)...
echo.

:: Run the universal launcher
python run_app.py %*

if %errorlevel% neq 0 (
    echo.
    echo [!] Application exited with code %errorlevel%.
    pause
)

endlocal
