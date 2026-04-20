@echo off
echo ================================================
echo   TEST ET REPARATION DE LA BASE DE DONNEES
echo ================================================
echo.

cd /d "%~dp0"
python test_et_reparer_bd.py

echo.
echo ================================================
echo Appuyez sur une touche pour fermer...
pause >nul
