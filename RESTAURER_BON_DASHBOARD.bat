@echo off
REM ╔════════════════════════════════════════════════════════════════════════════╗
REM ║                                                                            ║
REM ║        RESTAURATION DU BON DASHBOARD - Version du Backup                  ║
REM ║                                                                            ║
REM ╚════════════════════════════════════════════════════════════════════════════╝

echo.
echo  🔄 RESTAURATION EN COURS...
echo.

python RESTAURER_BON_DASHBOARD.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo  ✅ RESTAURATION RÉUSSIE!
    echo.
    echo  🚀 Le bon dashboard est restauré.
    echo.
    echo  ⏭️  Prochaine étape: Lancer le dashboard
    echo.
    echo     streamlit run dashboard.py
    echo.
    pause
) else (
    echo.
    echo  ❌ ERREUR durant la restauration!
    echo.
    pause
    exit /b 1
)
