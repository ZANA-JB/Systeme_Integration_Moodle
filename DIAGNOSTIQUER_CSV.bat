@echo off
chcp 65001 >nul
echo.
echo ============================================================================
echo 🔍 DIAGNOSTIC DE LA STRUCTURE DU FICHIER CSV
echo ============================================================================
echo.

python diagnose_csv_structure.py

echo.
echo ============================================================================
pause
