@echo off
chcp 65001 > nul
echo ═══════════════════════════════════════════════════════════════════
echo 🔧 CORRECTION AUTOMATIQUE DU DASHBOARD
echo ═══════════════════════════════════════════════════════════════════
echo.

echo 📋 Ce script va:
echo    1. Tester l'état actuel
echo    2. Créer des sauvegardes
echo    3. Appliquer toutes les corrections
echo    4. Générer la documentation
echo.

pause

echo.
echo ═══════════════════════════════════════════════════════════════════
echo 🧪 ÉTAPE 1/3: Test de l'état actuel
echo ═══════════════════════════════════════════════════════════════════
echo.

python test_dashboard_corrections.py

if errorlevel 1 (
    echo.
    echo ❌ Le test a échoué
    echo.
    pause
    exit /b 1
)

echo.
echo ✅ Test terminé
echo.
pause

echo.
echo ═══════════════════════════════════════════════════════════════════
echo 🔧 ÉTAPE 2/3: Application des corrections
echo ═══════════════════════════════════════════════════════════════════
echo.

python apply_dashboard_fixes.py

if errorlevel 1 (
    echo.
    echo ❌ L'application a échoué
    echo.
    pause
    exit /b 1
)

echo.
echo ✅ Corrections appliquées
echo.
pause

echo.
echo ═══════════════════════════════════════════════════════════════════
echo 📚 ÉTAPE 3/3: Prochaines étapes
echo ═══════════════════════════════════════════════════════════════════
echo.

echo ✅ Les corrections automatiques sont terminées!
echo.
echo 📝 Prochaines étapes MANUELLES:
echo.
echo    1. Ouvrir: INSTRUCTIONS_CORRECTIONS_DASHBOARD.md
echo    2. Suivre les instructions pour modifier dashboard.py
echo    3. Tester: streamlit run dashboard.py
echo.
echo 📁 Fichiers créés:
echo    • src\graphics_utils.py (module graphique)
echo    • backups\ (sauvegardes automatiques)
echo    • GUIDE_CORRECTIONS_DASHBOARD.md (documentation)
echo.
echo 🔍 Pour vérifier les corrections:
echo    • Ouvrir: README_CORRECTIONS_DASHBOARD.md
echo    • Consulter: CORRECTIONS_DASHBOARD_RESUME.md
echo.

pause

echo.
echo 🎯 Voulez-vous lancer le dashboard maintenant? (O/N)
set /p launch="Votre choix: "

if /i "%launch%"=="O" (
    echo.
    echo 🚀 Lancement du dashboard...
    echo.
    streamlit run dashboard.py
) else (
    echo.
    echo ℹ️  Pour lancer le dashboard plus tard:
    echo    streamlit run dashboard.py
    echo.
)

echo.
echo ═══════════════════════════════════════════════════════════════════
echo ✅ TERMINÉ!
echo ═══════════════════════════════════════════════════════════════════
echo.

pause
