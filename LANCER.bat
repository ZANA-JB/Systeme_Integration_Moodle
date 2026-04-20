@echo off
chcp 65001 > nul
cd /d "C:\Users\hp\projet_moodle_auto"

echo ============================================================
echo  ✨ SYSTÈME DE GESTION DES NOTES MOODLE
echo ============================================================
echo.
echo 🔍 Vérification de la syntaxe et correction des erreurs...
echo.

python test_system.py

pause
