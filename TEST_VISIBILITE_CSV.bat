@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════════
echo   TEST DE VISIBILITÉ - IMPORT MULTI-FICHIERS CSV
echo ════════════════════════════════════════════════════════════════
echo.
echo Ce script lance le dashboard pour vérifier que la section
echo d'import CSV est bien visible.
echo.
echo INSTRUCTIONS:
echo.
echo 1. Le dashboard va s'ouvrir dans votre navigateur
echo 2. Connectez-vous avec: admin / admin123
echo 3. Vous devriez voir la PAGE D'ACCUEIL
echo 4. LA SECTION D'IMPORT EST DÉJÀ VISIBLE !
echo    PAS BESOIN DE DÉFILER !
echo 5. Vous verrez IMMÉDIATEMENT une section avec fond ROSE/VIOLET:
echo    "📥 IMPORT MULTI-FICHIERS CSV"
echo 6. Juste en dessous, le formulaire d'upload de fichiers
echo.
echo Si vous ne voyez PAS cette section, contactez le support.
echo.
echo ════════════════════════════════════════════════════════════════
echo.
pause

cd /d "%~dp0"
python -m streamlit run src\main.py --server.port 8503

pause
