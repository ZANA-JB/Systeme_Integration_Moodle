@echo off
chcp 65001 >nul
echo.
echo ===============================================================================
echo 🗑️  SUPPRESSION DES BASES DE DONNÉES ANCIENNES
echo ===============================================================================
echo.
echo Ce script va supprimer les bases de données pour repartir de zéro.
echo.
echo Fichiers à supprimer :
echo   - data\resultats.db
echo   - data\test_resultats.db
echo   - data\test_corrections.db
echo.
pause
echo.

REM Supprimer les bases de données
if exist "data\resultats.db" (
    del /F "data\resultats.db"
    echo ✅ data\resultats.db supprimé
) else (
    echo ℹ️  data\resultats.db n'existe pas
)

if exist "data\test_resultats.db" (
    del /F "data\test_resultats.db"
    echo ✅ data\test_resultats.db supprimé
) else (
    echo ℹ️  data\test_resultats.db n'existe pas
)

if exist "data\test_corrections.db" (
    del /F "data\test_corrections.db"
    echo ✅ data\test_corrections.db supprimé
) else (
    echo ℹ️  data\test_corrections.db n'existe pas
)

echo.
echo ===============================================================================
echo ✅ TERMINÉ !
echo ===============================================================================
echo.
echo Maintenant :
echo   1. Lancez DEMARRAGE.bat
echo   2. Sélectionnez test_moodle.csv
echo   3. Vérifiez : 5 étudiants affichés (pas 207 !)
echo.
pause
