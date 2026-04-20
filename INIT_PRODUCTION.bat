@echo off
chcp 65001 > nul
title Initialisation Mode Production

echo ============================================================
echo    INITIALISATION DE LA BASE DE DONNÉES PRODUCTION
echo ============================================================
echo.

echo [1/3] Vérification de l'environnement...
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou pas dans le PATH
    pause
    exit /b 1
)
echo ✓ Python trouvé

echo.
echo [2/3] Initialisation de la base de données...
echo.
cd /d "%~dp0"
python src\init_production_data.py

if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de l'initialisation
    echo 💡 Vérifiez que les fichiers de données sont présents dans data/
    pause
    exit /b 1
)

echo.
echo [3/3] Configuration terminée
echo.
echo ============================================================
echo ✅ Base de données initialisée avec succès!
echo ============================================================
echo.
echo 📋 Comptes créés par défaut:
echo.
echo    👨‍💼 Admin:
echo       - Username: admin
echo       - Password: admin123
echo.
echo    👨‍🏫 Enseignant:
echo       - Username: prof1 ou enseignant
echo       - Password: prof123
echo.
echo    🎓 Étudiant:
echo       - Username: etudiant1
echo       - Password: etud123
echo.
echo ============================================================
echo.
echo 🚀 Pour démarrer en mode PRODUCTION:
echo    - Exécutez: DEMARRAGE_PRODUCTION.bat
echo.
echo 🔧 Pour démarrer en mode DÉVELOPPEMENT:
echo    - Exécutez: DEMARRAGE.bat
echo.
echo ============================================================
pause
