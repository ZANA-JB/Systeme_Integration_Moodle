@echo off
REM Script pour servir les pages d'aide localement en développement
REM Cela lance un serveur HTTP sur http://localhost:8888/

REM Vérifier si le dossier assets existe
if not exist "assets\" (
    echo Erreur: Le dossier 'assets' n'existe pas!
    echo Lancez ce script depuis la racine du projet (c:\Users\hp\projet_moodle_auto)
    pause
    exit /b 1
)

echo.
echo =========================================
echo Serveur d'Aide Local - 2IE Notes
echo =========================================
echo.
echo Le serveur va démarrer sur:
echo   📍 http://localhost:8888/
echo   📍 http://127.0.0.1:8888/
echo.
echo Accès aux pages:
echo   📚 Documentation: http://localhost:8888/assets/documentation_page.html
echo   💬 Support:       http://localhost:8888/assets/support_page.html
echo   🏠 Index:         http://localhost:8888/assets/
echo.
echo Appuyez sur CTRL+C pour arrêter le serveur
echo.

REM Lancer le serveur HTTP Python
cd /d "%~dp0"
python -m http.server 8888

pause
