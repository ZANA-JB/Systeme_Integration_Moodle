@echo off
chcp 65001 > nul
echo.
echo ========================================
echo  DÉMARRAGE SÉCURISÉ
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Test du système...
python test_production.py > nul 2>&1

if errorlevel 1 (
    echo ❌ Système non prêt pour la production
    echo.
    echo Causes possibles:
    echo   - Base de données non créée
    echo   - Erreur dans database.py
    echo   - Méthodes manquantes
    echo.
    echo 💡 Solutions:
    echo   [1] Lancer en mode DÉVELOPPEMENT (recommandé)
    echo   [2] Créer la base de données maintenant
    echo   [3] Corriger database.py
    echo   [4] Annuler
    echo.
    choice /C 1234 /N /M "Votre choix: "
    
    if errorlevel 4 goto :EOF
    if errorlevel 3 goto :FIX_DB
    if errorlevel 2 goto :CREATE_DB
    if errorlevel 1 goto :MODE_DEV
) else (
    echo ✅ Système prêt
    echo.
    echo Mode disponible:
    echo   [1] PRODUCTION (base de données SQLite)
    echo   [2] DÉVELOPPEMENT (comptes de test)
    echo.
    choice /C 12 /N /M "Votre choix: "
    
    if errorlevel 2 goto :MODE_DEV
    if errorlevel 1 goto :MODE_PROD
)

:MODE_PROD
echo.
echo ========================================
echo  MODE PRODUCTION
echo ========================================
set PRODUCTION_MODE=true
echo ✓ Mode: PRODUCTION
echo ✓ Base: data\resultats.db
echo ✓ Auth: Comptes créés
goto :LAUNCH

:MODE_DEV
echo.
echo ========================================
echo  MODE DÉVELOPPEMENT
echo ========================================
set PRODUCTION_MODE=false
echo ✓ Mode: DÉVELOPPEMENT
echo ✓ Auth: Comptes hardcodés
echo ✓ Comptes: admin/admin123, prof1/prof123, etudiant1/etud123
goto :LAUNCH

:CREATE_DB
echo.
echo ========================================
echo  CRÉATION BASE DE DONNÉES
echo ========================================
python src\create_admin.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de la création
    echo.
    pause
    goto :EOF
)
echo.
echo ✅ Base créée avec succès!
echo.
echo Lancement en mode PRODUCTION...
set PRODUCTION_MODE=true
goto :LAUNCH

:FIX_DB
echo.
echo ========================================
echo  CORRECTION database.py
echo ========================================
python fix_database.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de la correction
    pause
    goto :EOF
)
echo.
echo ✅ Correction terminée!
echo.
echo Re-test du système...
python test_production.py
if errorlevel 1 (
    echo.
    echo ❌ Problème persistant
    echo.
    echo Lancement en mode DÉVELOPPEMENT...
    set PRODUCTION_MODE=false
) else (
    echo.
    echo ✅ Système corrigé!
    echo.
    echo Lancement en mode PRODUCTION...
    set PRODUCTION_MODE=true
)
goto :LAUNCH

:LAUNCH
echo.
echo ========================================
echo  LANCEMENT DE L'APPLICATION
echo ========================================
echo.
echo ⚠️  Fermez cette fenêtre pour arrêter
echo.
python -m streamlit run src\main.py --server.port 8501 --server.address localhost
echo.
echo.
echo Application arrêtée
pause
goto :EOF
