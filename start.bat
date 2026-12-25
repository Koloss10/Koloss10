@echo off
setlocal
cd /d "%~dp0"

echo.
echo ===============================================
echo   Crypto Screener v60.2 - STARTER
echo ===============================================
echo.

where node.exe >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Node.js was not found in PATH.
  echo Install Node.js LTS and run this file again.
  echo.
  pause
  exit /b 1
)

node launcher.mjs
if errorlevel 1 (
  echo.
  echo [ERROR] Starter finished with code %errorlevel%.
  echo See server_start.log in this folder for details.
  echo.
  pause
)
exit /b %errorlevel%
