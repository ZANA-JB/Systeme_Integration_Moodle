@echo off
chcp 65001 > nul
cls
echo ============================================================
echo 🔧 CORRECTION COMPLÈTE DU SYSTÈME
echo ============================================================
echo.
echo Ce script va corriger TOUS les problèmes:
echo   ✅ Dashboards Admin, Enseignant, Étudiant
echo   ✅ Statistiques et graphiques manquants
echo   ✅ Exports CSV/Excel
echo   ✅ Génération bulletins PDF
echo   ✅ Erreurs de syntaxe (ligne 208)
echo   ✅ Erreurs de rechargement
echo   ✅ Problèmes base de données
echo.
echo ============================================================
echo.
pause

echo.
echo 🔄 Lancement de la correction...
echo.

py fix_system_complete.py

echo.
echo ============================================================
echo 📝 Vérification de la syntaxe...
echo ============================================================
echo.

py -m py_compile dashboard.py

if %ERRORLEVEL% EQU 0 (
    echo ✅ Syntaxe correcte!
    echo.
    echo ============================================================
    echo ✅ Correction terminée avec succès!
    echo ============================================================
    echo.
    echo 💡 Pour démarrer le système, lancez:
    echo    DEMARRER_SYSTEME.bat
    echo.
    echo OU exécutez manuellement:
    echo    py -m streamlit run dashboard.py
) else (
    echo ❌ Erreur de syntaxe détectée!
    echo 💡 Vérifiez le fichier dashboard.py
)
echo.
pause
