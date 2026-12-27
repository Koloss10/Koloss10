@echo off
chcp 65001 >nul
title Okavo - shortcuts
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0create-shortcuts.ps1"
if errorlevel 1 echo [ERROR] Shortcuts were not created. See the message above.
pause
