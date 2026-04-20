@echo off
chcp 65001 > nul
echo ============================================
echo   TEST COMPLET - MODE PRODUCTION
echo   Système de Gestion des Notes Moodle 5.0
echo ============================================
echo.

echo [1/5] Vérification de l'environnement...
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé
    pause
    exit /b 1
)
echo ✅ Python détecté

echo.
echo [2/5] Installation des dépendances...
pip install -q streamlit pandas plotly openpyxl requests reportlab > nul 2>&1
echo ✅ Dépendances installées

echo.
echo [3/5] Création de la structure de données...
if not exist "data" mkdir data
if not exist "output" mkdir output
if not exist "src\bulletins" mkdir src\bulletins
echo ✅ Répertoires créés

echo.
echo [4/5] Initialisation de la base de données...
python src\create_admin.py
if errorlevel 1 (
    echo ⚠️  Erreur lors de l'initialisation
    echo 💡 La base existe peut-être déjà
)

echo.
echo [5/5] Démarrage du dashboard en mode PRODUCTION...
echo.
echo ============================================
echo   🚀 LANCEMENT DU SERVEUR
echo ============================================
echo.
echo 📌 Accédez au dashboard via:
echo    👉 http://localhost:8501
echo.
echo 🔐 Identifiants par défaut:
echo    Admin      : admin / admin123
echo    Enseignant : prof / prof123
echo    Étudiant   : etudiant / etud123
echo.
echo ⚙️  Configuration API Moodle:
echo    1. Connectez-vous en tant qu'admin
echo    2. Allez dans la section "Extraction via API Moodle"
echo    3. Saisissez URL, Token et IDs des cours
echo    4. Testez la connexion puis extrayez les notes
echo.
echo 📊 Mode: PRODUCTION (base SQLite)
echo.
echo ============================================
echo   Appuyez sur Ctrl+C pour arrêter
echo ============================================
echo.

cd /d "%~dp0"
streamlit run src\main.py --server.headless=true --server.port=8501

pause
