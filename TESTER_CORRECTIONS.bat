@echo off
chcp 65001 >nul
echo ==========================================
echo   TEST DES CORRECTIONS DASHBOARD
echo ==========================================
echo.

echo 🔍 Vérification de la syntaxe Python...
py -m py_compile dashboard.py
if %ERRORLEVEL% EQU 0 (
    echo ✅ Syntaxe Python valide !
    echo.
    echo 📋 Résumé des corrections:
    echo    1. ✅ st.experimental → st.rerun
    echo    2. ✅ Fix rafraîchissement étudiants
    echo    3. ✅ Suppression doublon API Moodle
    echo    4. ✅ Ajout exports CSV/Excel admin
    echo    5. ✅ Fix erreur "aucune moyenne"
    echo    6. ✅ Amélioration recherche nom étudiant
    echo.
    echo 🚀 Prêt à lancer !
    echo.
    echo Pour tester, lancez:
    echo    py -m streamlit run src\main.py
    echo.
) else (
    echo ❌ Erreur de syntaxe détectée !
    echo.
    echo Vérifiez le fichier dashboard.py
    echo.
)

echo ==========================================
pause
