@echo off
chcp 65001 > nul
cls

echo ════════════════════════════════════════════════════════════════
echo  VÉRIFICATION AUTOMATIQUE - CORRECTIONS DASHBOARD
echo ════════════════════════════════════════════════════════════════
echo.

echo [1/3] Vérification de la syntaxe Python...
python check_dashboard_syntax.py
if %errorlevel% neq 0 (
    echo.
    echo ❌ ERREUR: Problème de syntaxe détecté!
    echo.
    pause
    exit /b 1
)

echo.
echo [2/3] Vérification de la présence des fichiers de documentation...
set files_ok=1

if not exist "CORRECTIONS_AFFICHAGE_PAR_ROLE.md" (
    echo ❌ Fichier manquant: CORRECTIONS_AFFICHAGE_PAR_ROLE.md
    set files_ok=0
)

if not exist "CHANGELOG_DASHBOARD_ROLE_FIX.md" (
    echo ❌ Fichier manquant: CHANGELOG_DASHBOARD_ROLE_FIX.md
    set files_ok=0
)

if not exist "RESUME_CORRECTIONS_DASHBOARD.txt" (
    echo ❌ Fichier manquant: RESUME_CORRECTIONS_DASHBOARD.txt
    set files_ok=0
)

if not exist "dashboard.py" (
    echo ❌ Fichier manquant: dashboard.py
    set files_ok=0
)

if %files_ok%==1 (
    echo ✅ Tous les fichiers nécessaires sont présents
) else (
    echo.
    echo ❌ ERREUR: Certains fichiers sont manquants!
    pause
    exit /b 1
)

echo.
echo [3/3] Vérification de l'intégrité du code...
echo.

REM Vérifier que les modifications sont présentes dans dashboard.py
findstr /C:"has_valid_data" dashboard.py >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ERREUR: La variable has_valid_data n'a pas été trouvée
    echo    Les corrections n'ont peut-être pas été appliquées correctement
    pause
    exit /b 1
)

findstr /C:"MODE DASHBOARD COMPLET" dashboard.py >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  ATTENTION: Commentaire 'MODE DASHBOARD COMPLET' non trouvé
)

findstr /C:"Rechargement automatique" dashboard.py >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  ATTENTION: Commentaire 'Rechargement automatique' non trouvé
)

echo ✅ Structure du code vérifiée
echo.

echo ════════════════════════════════════════════════════════════════
echo  RÉSULTAT DE LA VÉRIFICATION
echo ════════════════════════════════════════════════════════════════
echo.
echo ✅ Syntaxe Python : OK
echo ✅ Fichiers présents : OK
echo ✅ Intégrité du code : OK
echo.
echo ════════════════════════════════════════════════════════════════
echo  CORRECTIONS PRÊTES POUR LE TEST
echo ════════════════════════════════════════════════════════════════
echo.
echo Vous pouvez maintenant:
echo.
echo 1. Lancer le menu : MENU_CORRECTIONS_DASHBOARD.bat
echo 2. Tester directement : streamlit run main.py
echo 3. Lire la doc : type DEMARRAGE_RAPIDE_CORRECTIONS.txt
echo.
echo ════════════════════════════════════════════════════════════════
pause
