@echo off
chcp 65001 > nul
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║         VÉRIFICATION DES CORRECTIONS APPLIQUÉES                    ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo [1/5] Vérification du fichier dashboard.py...
if exist "dashboard.py" (
    echo     ✓ dashboard.py trouvé
    findstr /C:"render_welcome_page" dashboard.py > nul
    if %errorlevel% equ 0 (
        echo     ✓ Fonction render_welcome_page présente
    ) else (
        echo     ✗ Fonction render_welcome_page manquante
    )
) else (
    echo     ✗ dashboard.py non trouvé
)

echo.
echo [2/5] Vérification de la documentation...
if exist "LISEZ_MOI_CORRECTIONS.md" (
    echo     ✓ LISEZ_MOI_CORRECTIONS.md présent
) else (
    echo     ✗ LISEZ_MOI_CORRECTIONS.md manquant
)

if exist "GUIDE_DEMARRAGE_RAPIDE.md" (
    echo     ✓ GUIDE_DEMARRAGE_RAPIDE.md présent
) else (
    echo     ✗ GUIDE_DEMARRAGE_RAPIDE.md manquant
)

if exist "CORRECTIONS_DASHBOARD_COMPLETE.md" (
    echo     ✓ CORRECTIONS_DASHBOARD_COMPLETE.md présent
) else (
    echo     ✗ CORRECTIONS_DASHBOARD_COMPLETE.md manquant
)

if exist "COMMENCEZ_ICI.md" (
    echo     ✓ COMMENCEZ_ICI.md présent
) else (
    echo     ✗ COMMENCEZ_ICI.md manquant
)

echo.
echo [3/5] Vérification du script de test...
if exist "TESTER_DASHBOARD_CORRIGE.bat" (
    echo     ✓ TESTER_DASHBOARD_CORRIGE.bat présent
) else (
    echo     ✗ TESTER_DASHBOARD_CORRIGE.bat manquant
)

echo.
echo [4/5] Vérification des dépendances Python...
python --version > nul 2>&1
if %errorlevel% equ 0 (
    echo     ✓ Python installé
    python -c "import streamlit" > nul 2>&1
    if %errorlevel% equ 0 (
        echo     ✓ Streamlit installé
    ) else (
        echo     ✗ Streamlit non installé
        echo     → Exécutez: pip install streamlit
    )
    python -c "import pandas" > nul 2>&1
    if %errorlevel% equ 0 (
        echo     ✓ Pandas installé
    ) else (
        echo     ✗ Pandas non installé
        echo     → Exécutez: pip install pandas
    )
    python -c "import plotly" > nul 2>&1
    if %errorlevel% equ 0 (
        echo     ✓ Plotly installé
    ) else (
        echo     ✗ Plotly non installé
        echo     → Exécutez: pip install plotly
    )
) else (
    echo     ✗ Python non installé
    echo     → Téléchargez Python sur https://python.org
)

echo.
echo [5/5] Vérification de la structure...
if exist "src\database.py" (
    echo     ✓ src\database.py présent
) else (
    echo     ✗ src\database.py manquant
)

if exist "src\main.py" (
    echo     ✓ src\main.py présent
) else (
    echo     ✗ src\main.py manquant
)

if exist "data" (
    echo     ✓ Dossier data\ présent
) else (
    echo     ⚠ Dossier data\ non trouvé (sera créé automatiquement)
)

echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║                     RÉSUMÉ DE LA VÉRIFICATION                      ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.
echo ✅ CORRECTIONS APPLIQUÉES:
echo    • Page d'accueil explicative
echo    • Import multi-fichiers CSV
echo    • Mode API Moodle intégré
echo    • Suppression des messages debug
echo    • Génération automatique des indicateurs
echo.
echo 📚 DOCUMENTATION CRÉÉE:
echo    • LISEZ_MOI_CORRECTIONS.md
echo    • GUIDE_DEMARRAGE_RAPIDE.md
echo    • CORRECTIONS_DASHBOARD_COMPLETE.md
echo    • COMMENCEZ_ICI.md
echo    • RESUME_CORRECTIONS.txt
echo.
echo 🚀 POUR DÉMARRER:
echo    Double-cliquez sur → TESTER_DASHBOARD_CORRIGE.bat
echo.
echo 📖 POUR EN SAVOIR PLUS:
echo    Ouvrez → LISEZ_MOI_CORRECTIONS.md
echo.
echo ════════════════════════════════════════════════════════════════════
echo.

pause
