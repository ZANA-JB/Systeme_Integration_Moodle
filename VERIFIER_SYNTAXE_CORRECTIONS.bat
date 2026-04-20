@echo off
chcp 65001 > nul
echo ================================================================================
echo VÉRIFICATION DE LA SYNTAXE DES FICHIERS MODIFIÉS
echo ================================================================================
echo.

cd /d "%~dp0"

echo [1/2] Vérification de src\database.py...
python -m py_compile src\database.py
if %ERRORLEVEL% EQU 0 (
    echo    ✅ src\database.py - Syntaxe OK
) else (
    echo    ❌ src\database.py - ERREUR DE SYNTAXE
    pause
    exit /b 1
)

echo.
echo [2/2] Vérification de dashboard.py...
python -m py_compile dashboard.py
if %ERRORLEVEL% EQU 0 (
    echo    ✅ dashboard.py - Syntaxe OK
) else (
    echo    ❌ dashboard.py - ERREUR DE SYNTAXE
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo ✅ TOUS LES FICHIERS SONT VALIDES
echo ================================================================================
echo.
pause
