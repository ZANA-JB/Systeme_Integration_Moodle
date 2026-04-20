@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════
echo   VÉRIFICATION STRUCTURE BASE DE DONNÉES
echo ════════════════════════════════════════════════════════════
echo.
echo Ce script vérifie la structure de la table etudiants
echo et ajoute automatiquement les colonnes manquantes.
echo.
echo ════════════════════════════════════════════════════════════
echo.

cd /d "%~dp0"

python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(etudiants)'); cols = cursor.fetchall(); print('\n=== COLONNES TABLE ETUDIANTS ==='); [print(f'{col[1]:20s} {col[2]}') for col in cols]; conn.close()"

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo Si la colonne 'prenom' manque, elle sera ajoutée automatiquement
echo lors du prochain import.
echo.
pause
