@echo off
chcp 65001 > nul
cls
echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     🔧 RÉSOLUTION AUTOMATIQUE DES PROBLÈMES              ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo [ÉTAPE 1/5] Diagnostic...
echo.

REM Vérifier Python
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou pas dans le PATH
    echo.
    echo Installez Python depuis: https://www.python.org/downloads/
    pause
    goto :EOF
)
echo ✅ Python détecté

REM Vérifier la structure
if not exist "src\main.py" (
    echo ❌ Structure incorrecte - main.py introuvable
    pause
    goto :EOF
)
echo ✅ Structure du projet OK

REM Vérifier database.py
if not exist "src\database.py" (
    echo ❌ database.py introuvable
    pause
    goto :EOF
)
echo ✅ database.py présent

echo.
echo [ÉTAPE 2/5] Test du système production...
echo.

python test_production.py > test_result.txt 2>&1
if errorlevel 1 (
    echo ⚠️  Problèmes détectés en mode production
    echo.
    echo Détails:
    type test_result.txt
    echo.
    goto :FIX_ISSUES
) else (
    echo ✅ Système production opérationnel
    del test_result.txt
    goto :ALL_OK
)

:FIX_ISSUES
echo.
echo [ÉTAPE 3/5] Correction automatique...
echo.

REM Corriger database.py
echo → Correction de database.py...
python fix_database.py
if errorlevel 1 (
    echo    ❌ Erreur lors de la correction
) else (
    echo    ✅ database.py corrigé
)

REM Vérifier si la base existe
if not exist "data\resultats.db" (
    echo.
    echo → Base de données absente
    echo.
    echo Voulez-vous créer la base maintenant ?
    echo   [O] Oui - Créer la base (recommandé)
    echo   [N] Non - Utiliser le mode développement
    echo.
    choice /C ON /N /M "Votre choix: "
    
    if errorlevel 2 goto :USE_DEV_MODE
    if errorlevel 1 goto :CREATE_DB
)

echo.
echo [ÉTAPE 4/5] Re-test après corrections...
echo.

python test_production.py > nul 2>&1
if errorlevel 1 (
    echo ⚠️  Problèmes persistent
    echo.
    goto :USE_DEV_MODE
) else (
    echo ✅ Problèmes corrigés!
    goto :ALL_OK
)

:CREATE_DB
echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║         CRÉATION DE LA BASE DE DONNÉES                  ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

python src\create_admin.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de la création
    echo.
    goto :USE_DEV_MODE
)

echo.
echo ✅ Base de données créée avec succès!
goto :ALL_OK

:ALL_OK
echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║              ✅ SYSTÈME PRÊT                             ║
echo ╚══════════════════════════════════════════════════════════╝
echo.
echo [ÉTAPE 5/5] Lancement...
echo.
echo Mode: PRODUCTION
echo Base: data\resultats.db
echo.
echo Voulez-vous lancer l'application maintenant ?
choice /C ON /M "Lancer l'application"

if errorlevel 2 (
    echo.
    echo Pour lancer plus tard, utilisez:
    echo   DEMARRAGE_SECURISE.bat
    echo.
    pause
    goto :EOF
)

echo.
echo ⚠️  Fermez la fenêtre pour arrêter l'application
echo.
timeout /t 2 > nul

set PRODUCTION_MODE=true
python -m streamlit run src\main.py --server.port 8501 --server.address localhost

goto :EOF

:USE_DEV_MODE
echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║      ⚠️  BASCULEMENT EN MODE DÉVELOPPEMENT               ║
echo ╚══════════════════════════════════════════════════════════╝
echo.
echo Le mode production rencontre des problèmes.
echo Nous allons utiliser le mode DÉVELOPPEMENT.
echo.
echo ✓ Fonctionnalités identiques
echo ✓ Comptes de test pré-configurés
echo ✓ Pas de base de données nécessaire
echo.
echo Identifiants de test:
echo   Admin:      admin / admin123
echo   Enseignant: prof1 / prof123
echo   Étudiant:   etudiant1 / etud123
echo.
echo.
pause

echo Lancement en mode DÉVELOPPEMENT...
echo.
timeout /t 2 > nul

set PRODUCTION_MODE=false
python -m streamlit run src\main.py --server.port 8501 --server.address localhost

goto :EOF
