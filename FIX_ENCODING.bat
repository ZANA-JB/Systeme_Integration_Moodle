@echo off
chcp 65001 > nul
cls
echo ============================================================
echo      CORRECTION DES PROBLEMES D'ENCODAGE
echo ============================================================
echo.
echo [1] Correction du fichier BAT...
python fix_bat_encoding.py
echo.
echo [2] Correction des fichiers Python...
python fix_all_encoding_issues.py
echo.
echo [3] Verification terminee !
echo.
pause
