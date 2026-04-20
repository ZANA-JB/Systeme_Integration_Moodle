@echo off
echo ========================================
echo INITIALISATION DU PROJET MOODLE 5.0
echo ========================================
echo.

REM Vérifier Python
python --version > nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installé ou pas dans le PATH
    echo Téléchargez Python depuis https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python détecté
echo.

REM Créer les dossiers nécessaires
echo Création des dossiers...
if not exist "data" mkdir data
if not exist "data\exports_api" mkdir data\exports_api
if not exist "output" mkdir output
if not exist "output\bulletins" mkdir output\bulletins
if not exist "logs" mkdir logs
echo [OK] Dossiers créés
echo.

REM Installer les dépendances
echo Installation des dépendances Python...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERREUR] Échec d'installation des dépendances
    pause
    exit /b 1
)
echo [OK] Dépendances installées
echo.

REM Initialiser la base de données
echo Initialisation de la base de données...
python src\init_production_data.py
if errorlevel 1 (
    echo [ATTENTION] Erreur lors de l'initialisation
    echo Continuons quand même...
)
echo [OK] Base de données initialisée
echo.

REM Lancer les tests
echo Lancement des tests...
python test_complete.py
if errorlevel 1 (
    echo [ATTENTION] Certains tests ont échoué
    echo Consultez les détails ci-dessus
    echo.
    set /p CONTINUE="Voulez-vous continuer? (O/N): "
    if /i not "%CONTINUE%"=="O" exit /b 1
)
echo.

REM Créer un utilisateur admin si nécessaire
echo ========================================
echo CONFIGURATION INITIALE
echo ========================================
echo.
echo Un compte administrateur par défaut est créé:
echo   Username: admin
echo   Password: admin123
echo.
echo IMPORTANT: Changez ce mot de passe après la première connexion!
echo.

REM Créer un fichier .env pour la configuration
if not exist ".env" (
    echo Création du fichier de configuration .env...
    (
        echo # Configuration Moodle
        echo MOODLE_URL=https://moodle.example.com
        echo MOODLE_TOKEN=votre_token_ici
        echo.
        echo # Mode de production
        echo PRODUCTION_MODE=False
        echo.
        echo # Base de données
        echo DATABASE_PATH=data/resultats.db
    ) > .env
    echo [OK] Fichier .env créé
)
echo.

echo ========================================
echo INITIALISATION TERMINÉE
echo ========================================
echo.
echo Prochaines étapes:
echo 1. Configurez votre URL Moodle et token dans .env (optionnel)
echo 2. Lancez l'application avec: DEMARRAGE_PRODUCTION.bat
echo 3. Connectez-vous avec admin/admin123
echo 4. Configurez l'API Moodle dans l'interface
echo.
echo Documentation complète: GUIDE_COMPLET_MOODLE_5.md
echo.
pause
