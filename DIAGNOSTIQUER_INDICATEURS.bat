@echo off
chcp 65001 > nul
cls
echo ============================================================
echo      DIAGNOSTIC DES INDICATEURS DE PERFORMANCE
echo ============================================================
echo.

py diagnostic_indicateurs_new.py

echo.
echo Appuyez sur une touche pour quitter...
pause > nul
