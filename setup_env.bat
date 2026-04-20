@echo off
echo ========================================
echo Configuration de l'environnement Python
echo ========================================
echo.

echo Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installe ou pas dans le PATH
    echo Installez Python depuis https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

echo Suppression de l'ancien environnement si existant...
if exist ".venv" (
    rmdir /s /q .venv
    echo Ancien environnement supprime
)
echo.

echo Etape 1: Creation de l'environnement virtuel...
python -m venv .venv --clear
if errorlevel 1 (
    echo.
    echo ERREUR: Impossible de creer l'environnement virtuel
    echo.
    echo Solutions possibles:
    echo 1. Verifiez que Python est bien installe
    echo 2. Essayez: py -m venv .venv
    echo 3. Verifiez les permissions du dossier
    echo 4. Desactivez temporairement l'antivirus
    pause
    exit /b 1
)
echo OK - Environnement virtuel cree
echo.

echo Etape 2: Activation de l'environnement...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERREUR: Impossible d'activer l'environnement
    pause
    exit /b 1
)
echo OK - Environnement active
echo.

echo Etape 3: Mise a jour de pip...
python -m pip install --upgrade pip
echo OK - pip mis a jour
echo.

echo Etape 4: Installation des dependances...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERREUR: Impossible d'installer les dependances
    pause
    exit /b 1
)
echo.
echo ========================================
echo SUCCES! Environnement Python configure
echo ========================================
echo.
echo Pour activer l'environnement:
echo   .venv\Scripts\activate.bat
echo.
echo Pour lancer l'application:
echo   streamlit run dashboard.py
echo.
pause
