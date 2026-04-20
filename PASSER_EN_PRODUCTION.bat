@echo off
chcp 65001 > nul
echo.
echo ========================================
echo  PASSAGE EN MODE PRODUCTION
echo ========================================
echo.
echo Ce script va :
echo  1. Créer la base de données SQLite
echo  2. Créer le compte administrateur
echo  3. Optionnellement créer des comptes de démonstration
echo  4. Configurer le mode production
echo.
pause
echo.

cd /d "%~dp0"

echo [1/3] Création du compte administrateur...
python src\create_admin.py
if errorlevel 1 (
    echo.
    echo ERREUR lors de la création de l'admin!
    pause
    exit /b 1
)

echo.
echo [2/3] Configuration du mode production...
set PRODUCTION_MODE=true
echo PRODUCTION_MODE=true > .env
echo ✓ Variable d'environnement configurée

echo.
echo [3/3] Test de la base de données...
python -c "from src.database import ResultsDatabase; db = ResultsDatabase(); print('✓ Base de données accessible')"

echo.
echo ========================================
echo  ✅ PASSAGE EN PRODUCTION TERMINÉ
echo ========================================
echo.
echo Pour lancer l'application en mode production:
echo   python -m streamlit run src\main.py
echo.
echo Ou utilisez le fichier:
echo   DEMARRAGE_PRODUCTION.bat
echo.
pause
