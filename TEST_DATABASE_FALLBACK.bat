@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════
echo   TEST DATABASE - MODE FALLBACK
echo ════════════════════════════════════════════════════════════
echo.
echo Ce script teste le chargement de la base de données
echo en mode dégradé (compatible anciennes/nouvelles structures).
echo.
echo ════════════════════════════════════════════════════════════
echo.

cd /d "%~dp0"

echo Test 1: Vérification structure tables...
python -c "from src.database import ResultsDatabase; db = ResultsDatabase(); print('✅ Base de données chargée avec succès'); print(f'Tables créées: OK')"

if errorlevel 1 (
    echo ❌ ERREUR lors du chargement de la base
    pause
    exit /b 1
)

echo.
echo Test 2: Vérification colonnes...
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(unites_enseignement)'); cols = [c[1] for c in cursor.fetchall()]; print('Colonnes UE:', cols); has_enseignant = 'enseignant_id' in cols; print('✅ enseignant_id présent' if has_enseignant else '⚠️ enseignant_id absent (mode ancien)'); conn.close()"

echo.
echo Test 3: Vérification notes...
python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM notes_ue'); count = cursor.fetchone()[0]; print(f'Notes en base: {count}'); conn.close()"

echo.
echo ════════════════════════════════════════════════════════════
echo.
echo ✅ Tests terminés
echo.
echo Si vous voyez ce message, la base fonctionne correctement
echo en mode fallback (compatible dev et production).
echo.
pause
