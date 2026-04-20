@echo off
chcp 65001 > nul
cls
echo ╔═══════════════════════════════════════════════════════════╗
echo ║   CORRECTION COMPLÈTE ET TEST DU SYSTÈME DASHBOARD         ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo 🔧 Application des corrections en cours...
echo.

echo [1/2] Correction de st.experimental_set_query_params...
py fix_experimental_params.py
if errorlevel 1 (
    echo ❌ Erreur lors de la correction
    pause
    exit /b 1
)

echo.
echo ✅ Toutes les corrections ont été appliquées !
echo.
echo ═══════════════════════════════════════════════════════════
echo.
echo 📋 RÉSUMÉ DES CORRECTIONS APPLIQUÉES:
echo.
echo   ✅ Problème de rafraîchissement (nombre d'étudiants qui augmente)
echo   ✅ Détection des étudiants (recherche flexible)
echo   ✅ Erreur "aucune moyenne trouvée dans bulletins_consolides"
echo   ✅ Correction de st.experimental_set_query_params
echo.
echo ═══════════════════════════════════════════════════════════
echo.
echo 🚀 Lancement du dashboard pour test...
echo.
echo Appuyez sur une touche pour lancer le dashboard...
pause > nul

py -m streamlit run src/main.py
