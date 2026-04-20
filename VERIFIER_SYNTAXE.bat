@echo off
echo ============================================================
echo Verification de la syntaxe des fichiers Python
echo ============================================================
python verify_syntax.py
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================================
    echo SUCCES: Tous les fichiers sont corrects !
    echo ============================================================
) else (
    echo.
    echo ============================================================
    echo ERREUR: Des problemes de syntaxe ont ete detectes
    echo ============================================================
)
pause
