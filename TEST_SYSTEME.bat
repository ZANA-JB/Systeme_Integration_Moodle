@echo off
chcp 65001 >nul
cls

echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║              🧪 TEST DU SYSTÈME - Vérification Complète                     ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo 📅 Date : %date% %time%
echo 🎯 Objectif : Vérifier que toutes les corrections sont appliquées
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

echo 🔍 Lancement des tests...
echo.

python test_systeme.py

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

if %ERRORLEVEL% EQU 0 (
    echo ✅ TESTS RÉUSSIS !
    echo.
    echo Vous pouvez maintenant :
    echo   1. Lancer l'application : DEMARRAGE_PRODUCTION.bat
    echo   2. Appliquer les corrections dashboard : python appliquer_corrections.py
) else (
    echo ❌ CERTAINS TESTS ONT ÉCHOUÉ
    echo.
    echo Consultez les erreurs ci-dessus et :
    echo   • Installer schedule : pip install schedule
    echo   • Vérifier les fichiers manquants
    echo   • Consulter CORRECTIONS_MAIN.txt
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
pause
