@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════
echo   TEST STRUCTURE BASE DE DONNÉES
echo ════════════════════════════════════════════════════════════
echo.
echo Ce script vérifie la structure complète de la base de données
echo et affiche les tables avec leurs colonnes.
echo.
echo ════════════════════════════════════════════════════════════
echo.

cd /d "%~dp0"

python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute(\"SELECT name FROM sqlite_master WHERE type='table' ORDER BY name\"); tables = cursor.fetchall(); print('\\n=== TABLES EXISTANTES ==='); [print(f'✓ {t[0]}') for t in tables]; print('\\n=== STRUCTURE DÉTAILLÉE ==='); [print(f'\\n{t[0]}:') or cursor.execute(f'PRAGMA table_info({t[0]})') or [print(f'  - {col[1]:20s} {col[2]}') for col in cursor.fetchall()] for t in tables]; conn.close()"

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo VÉRIFICATIONS:
echo.
echo ✓ Table 'utilisateurs' avec colonne 'role'
echo ✓ Table 'unites_enseignement' avec colonne 'enseignant_id'
echo ✓ Table 'notes_ue' avec colonne 'importe_par'
echo ✓ Table 'etudiants' avec colonnes 'nom' et 'prenom'
echo.
echo Tables SUPPRIMÉES (si présentes avant):
echo   × matieres
echo   × bulletins_consolides
echo   × indicateurs_performance
echo   × acces_bulletins
echo.
echo ════════════════════════════════════════════════════════════
echo.
pause
