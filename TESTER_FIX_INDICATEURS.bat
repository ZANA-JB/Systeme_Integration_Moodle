@echo off
chcp 65001 > nul
echo ============================================================
echo TEST DES CORRECTIONS - BULLETINS ET INDICATEURS
echo ============================================================
echo.

python test_bulletins_fix.py

echo.
echo ============================================================
echo Test termine - Appuyez sur une touche pour quitter
echo ============================================================
pause > nul
