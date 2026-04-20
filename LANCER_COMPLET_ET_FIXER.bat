@echo off
REM 🚀 Lance le système complet avec correction en temps réel

setlocal enabledelayedexpansion

cls
echo.
echo ╔═══════════════════════════════════════════════════════════════════════════╗
echo ║                                                                           ║
echo ║        🚀 LANCEMENT COMPLET DU SYSTÈME - CORRECTION EN TEMPS RÉEL         ║
echo ║                                                                           ║
echo ║   • Restaure le BON dashboard (notes, pas notes_ue)                      ║
echo ║   • Initialise le système                                                ║
echo ║   • Lance streamlit                                                      ║
echo ║   • Corrige les erreurs en temps réel                                    ║
echo ║                                                                           ║
echo ╚═══════════════════════════════════════════════════════════════════════════╝
echo.

cd /d C:\Users\hp\projet_moodle_auto

python LANCER_COMPLET_ET_FIXER.py

if !ERRORLEVEL! NEQ 0 (
    echo.
    echo ❌ Une erreur s'est produite.
    echo.
    pause
    exit /b 1
)
