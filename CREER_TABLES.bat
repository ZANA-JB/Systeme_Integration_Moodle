@echo off
echo ============================================================
echo CREATION DES TABLES MANQUANTES
echo ============================================================
echo.

cd src
python create_missing_tables.py

echo.
echo ============================================================
pause
