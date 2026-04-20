@echo off
REM ╔══════════════════════════════════════════════════════════════════════════════╗
REM ║                                                                              ║
REM ║                    SYSTÈME DE GESTION DES NOTES MOODLE                       ║
REM ║                                                                              ║
REM ║                     Menu de Commandes - Guide Rapide                         ║
REM ║                                                                              ║
REM ╚══════════════════════════════════════════════════════════════════════════════╝

:menu
cls
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║  SYSTÈME DE GESTION DES NOTES MOODLE - MENU PRINCIPAL                       ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo [1] VÉRIFIER l'intégrité du système
echo [2] DÉMARRER le dashboard (Streamlit)
echo [3] DÉMARRER avec vérifications automatiques
echo [4] CONSULTER la documentation
echo [5] LANCER les tests
echo [6] VOIR la base de données
echo [7] QUITTER
echo.
set /p choice=Choisissez une option (1-7): 

if "%choice%"=="1" goto verify
if "%choice%"=="2" goto start
if "%choice%"=="3" goto start_auto
if "%choice%"=="4" goto docs
if "%choice%"=="5" goto tests
if "%choice%"=="6" goto database
if "%choice%"=="7" goto end
echo Choix invalide!
timeout /t 2
goto menu

:verify
echo.
echo [*] VÉRIFICATION DU SYSTÈME EN COURS...
echo.
python VERIFY_RESTORATION.py
echo.
pause
goto menu

:start
echo.
echo [*] DÉMARRAGE DU DASHBOARD...
echo.
echo  ⓘ Le dashboard s'ouvrira à: http://localhost:8501
echo  ⓘ Appuyez sur Ctrl+C pour arrêter le serveur
echo.
timeout /t 2
streamlit run dashboard.py
goto menu

:start_auto
echo.
echo [*] DÉMARRAGE AUTOMATISÉ...
echo.
python START_SYSTEM.py
goto menu

:docs
cls
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║  DOCUMENTATION DISPONIBLE                                                   ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo [1] PLAN_ACTION.md         - Guide étape par étape ⭐ COMMENCER ICI
echo [2] RESTORATION_GUIDE.md   - Utilisation et dépannage
echo [3] ROOT_CAUSE_ANALYSIS.md - Analyse des problèmes
echo [4] RESTAURATION_COMPLETE.md - Résumé complet
echo [5] Retour au menu
echo.
set /p doc_choice=Choisissez (1-5): 

if "%doc_choice%"=="1" goto view_plan
if "%doc_choice%"=="2" goto view_guide
if "%doc_choice%"=="3" goto view_analysis
if "%doc_choice%"=="4" goto view_complete
if "%doc_choice%"=="5" goto menu

:view_plan
more PLAN_ACTION.md
goto docs

:view_guide
more RESTORATION_GUIDE.md
goto docs

:view_analysis
more ROOT_CAUSE_ANALYSIS.md
goto docs

:view_complete
more RESTAURATION_COMPLETE.md
goto docs

:tests
cls
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║  TESTS DISPONIBLES                                                          ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo [1] Test vérification complète (VERIFY_RESTORATION.py)
echo [2] Test pipeline import (test_pipeline.py)
echo [3] Test initialisation système (test_system_restoration.py)
echo [4] Retour au menu
echo.
set /p test_choice=Choisissez (1-4): 

if "%test_choice%"=="1" goto test1
if "%test_choice%"=="2" goto test2
if "%test_choice%"=="3" goto test3
if "%test_choice%"=="4" goto menu

:test1
echo.
echo [*] LANCEMENT TEST COMPLET...
echo.
python VERIFY_RESTORATION.py
pause
goto tests

:test2
echo.
echo [*] LANCEMENT TEST PIPELINE...
echo.
python test_pipeline.py
pause
goto tests

:test3
echo.
echo [*] LANCEMENT TEST INITIALISATION...
echo.
python test_system_restoration.py
pause
goto tests

:database
cls
echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║  CONSULTATION BASE DE DONNÉES                                               ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo [1] Voir tous les utilisateurs
echo [2] Voir les notes importées
echo [3] Voir les bulletins générés
echo [4] Voir les indicateurs
echo [5] Voir l'état des tables
echo [6] Retour au menu
echo.
set /p db_choice=Choisissez (1-6): 

if "%db_choice%"=="1" goto db1
if "%db_choice%"=="2" goto db2
if "%db_choice%"=="3" goto db3
if "%db_choice%"=="4" goto db4
if "%db_choice%"=="5" goto db5
if "%db_choice%"=="6" goto menu

:db1
echo.
echo [*] UTILISATEURS...
echo.
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT id, username, role, actif FROM utilisateurs'); rows = cursor.fetchall(); [print(f'{row[0]:3} | {row[1]:20} | {row[2]:12} | {row[3]}') for row in rows]; conn.close()"
echo.
pause
goto database

:db2
echo.
echo [*] NOTES IMPORTÉES...
echo.
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM notes_ue'); print(f'Total notes: {cursor.fetchone()[0]}'); conn.close()"
echo.
pause
goto database

:db3
echo.
echo [*] BULLETINS GÉNÉRÉS...
echo.
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM bulletins_consolides'); print(f'Total bulletins: {cursor.fetchone()[0]}'); conn.close()"
echo.
pause
goto database

:db4
echo.
echo [*] INDICATEURS...
echo.
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM indicateurs_performance'); print(f'Total indicateurs: {cursor.fetchone()[0]}'); conn.close()"
echo.
pause
goto database

:db5
echo.
echo [*] ÉTAT DES TABLES...
echo.
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute(\"SELECT name FROM sqlite_master WHERE type='table' ORDER BY name\"); tables = [row[0] for row in cursor.fetchall()]; [print(f'{table:30}', end=' '); cursor.execute(f'SELECT COUNT(*) FROM {table}'); print(f'- {cursor.fetchone()[0]} records') for table in tables]; conn.close()"
echo.
pause
goto database

:end
echo.
echo Merci d'avoir utilisé le système de gestion des notes Moodle!
echo.
echo 👍 À bientôt!
echo.
exit /b

REM ╔══════════════════════════════════════════════════════════════════════════════╗
REM ║  COMMANDES DIRECTES EN LIGNE                                                 ║
REM ║  Vous pouvez aussi utiliser directement:                                     ║
REM ║                                                                              ║
REM ║  python VERIFY_RESTORATION.py              - Vérifier le système             ║
REM ║  streamlit run dashboard.py                - Démarrer le dashboard           ║
REM ║  python START_SYSTEM.py                    - Démarrage automatisé            ║
REM ║  python test_pipeline.py                   - Test du pipeline               ║
REM ║                                                                              ║
REM ╚══════════════════════════════════════════════════════════════════════════════╝
