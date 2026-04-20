@echo off
chcp 65001 > nul
echo ================================================================================
echo TEST DES CORRECTIONS DES INDICATEURS
echo ================================================================================
echo.

cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    echo Utilisation de l'environnement virtuel .venv
    .venv\Scripts\python.exe test_corrections_indicateurs.py
) else if exist "venv\Scripts\python.exe" (
    echo Utilisation de l'environnement virtuel venv
    venv\Scripts\python.exe test_corrections_indicateurs.py
) else (
    echo Utilisation de Python système
    python test_corrections_indicateurs.py
)

echo.
echo ================================================================================
echo.
pause
