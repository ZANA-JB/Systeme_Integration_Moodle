@echo off
chcp 65001 > nul
cls
echo ============================================================
echo   CORRECTION AUTOMATIQUE DES INDICATEURS DE PERFORMANCE
echo ============================================================
echo.
echo Ce script va :
echo    1. Verifier les notes en base de donnees
echo    2. Supprimer les bulletins obsoletes
echo    3. Regenerer les bulletins consolides
echo    4. Recalculer les indicateurs de performance
echo.
echo Assurez-vous que les donnees ont ete importees avant
echo.
pause
echo.
echo ============================================================
echo LANCEMENT DE LA CORRECTION...
echo ============================================================
echo.

python test_bulletins_fix.py

echo.
if %ERRORLEVEL% EQU 0 (
    echo ============================================================
    echo CORRECTION TERMINEE AVEC SUCCES !
    echo ============================================================
    echo.
    echo Prochaines etapes :
    echo    1. Lancer le dashboard : run_streamlit.bat
    echo    2. Se connecter en tant qu'admin
    echo    3. Verifier que les indicateurs s'affichent
    echo.
) else (
    echo ============================================================
    echo ERREUR LORS DE LA CORRECTION
    echo ============================================================
    echo.
    echo Actions possibles :
    echo    1. Verifier que les fichiers CSV ont ete importes
    echo    2. Lire le fichier CORRECTION_INDICATEURS.md
    echo    3. Executer : python test_bulletins_fix.py
    echo.
)

echo.
echo Appuyez sur une touche pour quitter...
pause > nul
