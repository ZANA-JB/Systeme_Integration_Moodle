@echo off
echo ========================================
echo TEST CHARGEMENT AUTOMATIQUE
echo ========================================
echo.

echo [1] Suppression bases de donnees...
cd /d "%~dp0"
if exist "data\resultats.db" del /q "data\resultats.db"
if exist "data\test_resultats.db" del /q "data\test_resultats.db"
if exist "data\test_corrections.db" del /q "data\test_corrections.db"
echo OK - Bases supprimees
echo.

echo [2] Verification fichiers CSV...
if exist "data\test_moodle.csv" (
    echo OK - test_moodle.csv existe
) else (
    echo ERREUR - test_moodle.csv introuvable!
    pause
    exit /b 1
)
echo.

echo [3] Lancement dashboard...
echo Le fichier le plus petit sera charge automatiquement
echo.
python dashboard.py

pause
