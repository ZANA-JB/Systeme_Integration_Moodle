@echo off
chcp 65001 >nul
echo.
echo ================================================
echo    TEST DES CORRECTIONS DE CONTRAINTES UNIQUES
echo ================================================
echo.

cd /d "%~dp0"

python test_unique_constraints.py

echo.
echo ================================================
pause
