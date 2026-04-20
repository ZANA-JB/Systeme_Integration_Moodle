@echo off
chcp 65001 > nul
title Diagnostic Mode Production

echo ============================================================
echo    DIAGNOSTIC DE LA BASE DE DONNÉES PRODUCTION
echo ============================================================
echo.

cd /d "%~dp0"

python src\diagnose_production.py

echo.
echo ============================================================
pause
