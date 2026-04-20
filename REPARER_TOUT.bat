@echo off
chcp 65001 > nul
cls
echo ============================================================
echo   REPARATION COMPLETE DU SYSTEME
echo ============================================================
echo.
echo [Etape 1] Correction encodage...
python fix_now.py
echo.
echo [Etape 2] Test diagnostic...
python diagnostic_indicateurs.py
echo.
echo ============================================================
echo   TERMINE
echo ============================================================
pause
