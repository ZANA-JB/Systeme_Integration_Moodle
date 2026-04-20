@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════
echo   RÉPARATION RAPIDE BASE DE DONNÉES
echo ════════════════════════════════════════════════════════════
echo.
echo Ce script répare la base de données en cas d'erreur.
echo.
echo OPTIONS:
echo   1. Migrer l'ancienne base (ajouter colonnes manquantes)
echo   2. Recréer la base (ATTENTION: perte de données!)
echo   3. Sauvegarder puis recréer
echo   4. Annuler
echo.
echo ════════════════════════════════════════════════════════════
echo.

set /p choix="Votre choix (1-4): "

if "%choix%"=="1" goto migrate
if "%choix%"=="2" goto recreate
if "%choix%"=="3" goto backup
if "%choix%"=="4" goto end

:migrate
echo.
echo 🔧 MIGRATION EN COURS...
echo.
python -c "from src.database import ResultsDatabase; db = ResultsDatabase(); print('✅ Migration automatique terminée')"
echo.
echo Vérification...
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(unites_enseignement)'); cols = [c[1] for c in cursor.fetchall()]; print('Colonnes:', cols); conn.close()"
goto end

:recreate
echo.
echo ⚠️ ATTENTION: Cela va supprimer toutes les données!
set /p confirm="Êtes-vous sûr? (oui/non): "
if not "%confirm%"=="oui" goto end
echo.
echo 🗑️ Suppression base existante...
if exist data\resultats.db del /q data\resultats.db
echo.
echo 🔨 Création nouvelle base...
python -c "from src.database import ResultsDatabase; db = ResultsDatabase(); print('✅ Nouvelle base créée')"
goto end

:backup
echo.
echo 💾 Sauvegarde en cours...
if exist data\resultats.db (
    copy /y data\resultats.db data\resultats_backup_%date:~-4,4%%date:~-7,2%%date:~-10,2%_%time:~0,2%%time:~3,2%.db
    echo ✅ Sauvegarde créée
)
echo.
echo 🗑️ Suppression base existante...
del /q data\resultats.db
echo.
echo 🔨 Création nouvelle base...
python -c "from src.database import ResultsDatabase; db = ResultsDatabase(); print('✅ Nouvelle base créée')"
goto end

:end
echo.
echo ════════════════════════════════════════════════════════════
echo.
pause
