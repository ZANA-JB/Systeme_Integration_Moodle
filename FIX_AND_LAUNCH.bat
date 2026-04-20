@echo off
REM -*- coding: utf-8 -*-
chcp 65001 > nul
setlocal enabledelayedexpansion

cd /d "C:\Users\hp\projet_moodle_auto"

echo.
echo ============================================================
echo  🔍 RESTAURATION DU DASHBOARD - VERSION CORRECTE
echo ============================================================
echo.
echo Analyse en cours...
echo.

REM Exécuter l'analyse/restauration
python analyze_dashboard.py

echo.
echo ============================================================
echo  🚀 LANCEMENT DE L'APPLICATION
echo ============================================================
echo.
echo Adresse: http://localhost:8501
echo.
echo Appuyez sur Ctrl+C pour arrêter le serveur
echo.

py -m streamlit run main.py

pause
