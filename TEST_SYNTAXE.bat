@echo off
chcp 65001 > nul
cls
echo ============================================================
echo 🔍 TEST DE SYNTAXE
echo ============================================================
echo.
echo Vérification de la syntaxe Python...
echo.

py -m py_compile dashboard.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ dashboard.py : Syntaxe correcte!
    echo.
) else (
    echo.
    echo ❌ dashboard.py : Erreur de syntaxe détectée!
    echo.
    goto end
)

py -m py_compile src\database.py

if %ERRORLEVEL% EQU 0 (
    echo ✅ src\database.py : Syntaxe correcte!
    echo.
) else (
    echo ❌ src\database.py : Erreur de syntaxe détectée!
    echo.
    goto end
)

echo ============================================================
echo ✅ TOUS LES FICHIERS SONT CORRECTS
echo ============================================================
echo.
echo Vous pouvez maintenant lancer:
echo   DEMARRER_SYSTEME.bat
echo.

:end
pause
