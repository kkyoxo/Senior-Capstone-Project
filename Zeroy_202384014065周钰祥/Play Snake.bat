@echo off
setlocal
cd /d "%~dp0"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\launch.ps1"
if errorlevel 1 (
    echo.
    echo [ERROR] The game could not start.
    echo Keep runtime.zip and the tools\launch.ps1 file in this folder,
    echo then try again.
    echo.
    pause
    exit /b 1
)

exit /b 0
