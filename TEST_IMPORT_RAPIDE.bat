@echo off
REM Script de test rapide pour l'import de fichiers
echo ============================================================
echo   TEST IMPORT FICHIERS - PROJET MOODLE AUTO
echo ============================================================
echo.

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH
    echo.
    echo Installez Python depuis: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python detecte
echo.

REM Vérifier que le dossier data existe
if not exist "data" (
    echo [INFO] Creation du dossier data/
    mkdir data
)

echo [OK] Dossier data/ present
echo.

REM Compter les fichiers
set /a count=0
for %%f in (data\*.csv data\*.xlsx data\*.xls) do set /a count+=1

if %count% == 0 (
    echo [ATTENTION] Aucun fichier trouve dans data/
    echo.
    echo Placez vos fichiers CSV ou Excel dans le dossier data/
    echo puis relancez ce script.
    echo.
    pause
    exit /b 0
)

echo [OK] %count% fichier(s) trouve(s) dans data/
echo.

echo ============================================================
echo   LANCEMENT DU TEST
echo ============================================================
echo.

REM Lancer le test
python test_file_import.py

echo.
echo ============================================================
echo   TEST TERMINE
echo ============================================================
echo.

pause
