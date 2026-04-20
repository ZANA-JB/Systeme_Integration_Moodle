@echo off
chcp 65001 > nul
echo.
echo ========================================
echo  DÉMARRAGE EN MODE PRODUCTION
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Test de la base de données...
python test_production.py
if errorlevel 1 (
    echo.
    echo ❌ ERREUR: La base de données n'est pas prête!
    echo.
    echo Voulez-vous:
    echo   1. Créer la base de données maintenant
    echo   2. Lancer en mode développement
    echo   3. Annuler
    echo.
    choice /C 123 /N /M "Votre choix (1/2/3): "
    
    if errorlevel 3 goto :EOF
    if errorlevel 2 goto :MODE_DEV
    if errorlevel 1 goto :CREATE_DB
)

echo ✅ Base de données prête
echo.

REM Définir le mode production
set PRODUCTION_MODE=true

echo [2/3] Configuration...
echo Mode: PRODUCTION
echo Base de données: data\resultats.db
echo.

echo [3/3] Lancement de l'application...
echo.
echo ⚠️  Fermez cette fenêtre pour arrêter l'application
echo.

python -m streamlit run src\main.py --server.port 8501 --server.address localhost

pause
goto :EOF

:CREATE_DB
echo.
echo Création de la base de données...
python src\init_production_data.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de la création!
    pause
    goto :EOF
)
echo.
echo ✅ Base créée! Relancer le script.
pause
goto :EOF

:MODE_DEV
echo.
echo Lancement en mode DÉVELOPPEMENT...
set PRODUCTION_MODE=false
python -m streamlit run src\main.py --server.port 8501 --server.address localhost
pause
goto :EOF
