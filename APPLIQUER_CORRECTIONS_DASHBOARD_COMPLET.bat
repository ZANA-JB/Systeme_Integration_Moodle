@echo off
chcp 65001 > nul
echo ===============================================
echo CORRECTION COMPLÈTE DE TOUS LES PROBLÈMES DU DASHBOARD
echo ===============================================
echo.

py fix_all_dashboard_complete.py

echo.
echo Appuyez sur une touche pour continuer...
pause > nul
