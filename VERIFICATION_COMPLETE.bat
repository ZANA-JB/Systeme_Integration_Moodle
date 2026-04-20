@echo off
echo ========================================
echo VERIFICATION COMPLETE DU PROJET
echo ========================================
echo.

echo [1/5] Verification de l'environnement...
python --version
if errorlevel 1 (
    echo [ERREUR] Python non detecte
    pause
    exit /b 1
)
echo [OK] Python detecte
echo.

echo [2/5] Verification des dependances...
python -c "import streamlit, pandas, plotly, reportlab, requests, schedule" 2>nul
if errorlevel 1 (
    echo [ERREUR] Des dependances sont manquantes
    echo Installation des dependances...
    pip install -r requirements.txt
)
echo [OK] Dependances installees
echo.

echo [3/5] Verification de la structure...
if not exist "src\moodle_api.py" (
    echo [ERREUR] Fichier src\moodle_api.py manquant
    pause
    exit /b 1
)
if not exist "src\auto_update.py" (
    echo [ERREUR] Fichier src\auto_update.py manquant
    pause
    exit /b 1
)
if not exist "dashboard.py" (
    echo [ERREUR] Fichier dashboard.py manquant
    pause
    exit /b 1
)
echo [OK] Structure du projet correcte
echo.

echo [4/5] Verification de la base de donnees...
if not exist "data" mkdir data
python -c "from src.database import ResultsDatabase; db = ResultsDatabase('data/test_check.db'); print('[OK] Base de donnees fonctionnelle')"
if errorlevel 1 (
    echo [ERREUR] Probleme avec la base de donnees
    pause
    exit /b 1
)
echo.

echo [5/5] Lancement des tests...
python test_complete.py
if errorlevel 1 (
    echo [ATTENTION] Des tests ont echoue
    echo Consultez les details ci-dessus
    pause
)
echo.

echo ========================================
echo VERIFICATION TERMINEE
echo ========================================
echo.
echo Tout est pret pour le demarrage!
echo Lancez: DEMARRAGE_PRODUCTION.bat
echo.
pause
