@echo off
echo ========================================
echo Configuration avec py launcher
echo ========================================
echo.

echo Verification de Python...
py --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installe
    pause
    exit /b 1
)
py --version
echo.

echo Suppression ancien environnement...
if exist ".venv" rmdir /s /q .venv
echo.

echo Creation environnement virtuel avec py...
py -m venv .venv
if errorlevel 1 (
    echo ERREUR: Echec creation environnement
    pause
    exit /b 1
)
echo OK
echo.

echo Activation...
call .venv\Scripts\activate.bat
echo.

echo Mise a jour pip...
python -m pip install --upgrade pip --quiet
echo.

echo Installation dependances (dernieres versions compatibles)...
pip install --upgrade pip setuptools wheel
pip install numpy
pip install -r requirements.txt
echo.
echo TERMINE!
echo.
echo Pour activer: .venv\Scripts\activate.bat
pause
