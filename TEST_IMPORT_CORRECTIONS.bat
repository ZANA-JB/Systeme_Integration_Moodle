@echo off
chcp 65001 >nul
echo.
echo ===============================================================================
echo 🧪 TEST DES CORRECTIONS D'IMPORT DE FICHIERS
echo ===============================================================================
echo.
echo Ce script teste que les corrections appliquées fonctionnent correctement :
echo   ✅ Pas de persistence des données entre fichiers
echo   ✅ Pas de duplication lors de traitements multiples
echo   ✅ Recalcul correct des indicateurs
echo.
echo ===============================================================================
echo.

REM Vérifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou n'est pas dans le PATH
    echo 💡 Installez Python depuis https://www.python.org/
    pause
    exit /b 1
)

echo ✅ Python détecté
echo.

REM Exécuter les tests
echo 🔄 Lancement des tests...
echo.
python test_import_corrections.py

if errorlevel 1 (
    echo.
    echo ===============================================================================
    echo ❌ CERTAINS TESTS ONT ÉCHOUÉ
    echo ===============================================================================
    echo.
    echo 💡 Consultez les messages ci-dessus pour plus de détails
    echo.
) else (
    echo.
    echo ===============================================================================
    echo ✅ TOUS LES TESTS SONT RÉUSSIS !
    echo ===============================================================================
    echo.
    echo 🎉 Les corrections d'import de fichiers fonctionnent parfaitement
    echo 🚀 Vous pouvez utiliser l'application en toute confiance
    echo.
)

pause
