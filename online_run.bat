@echo off
setlocal enabledelayedexpansion

title Antigravity - Online Server Launcher (0.0.0.0)
color 0A

echo ================================================================
echo           ANTIGRAVITY - ONLINE SERVER LAUNCHER
echo              Binding to 0.0.0.0 for LAN / Cloud
echo ================================================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

python online_run.py %*

if %errorlevel% neq 0 (
    echo.
    echo [!] Server exited with code %errorlevel%.
    pause
)

endlocal
