@echo off
chcp 65001 > nul
cls
echo ============================================================
echo 🔍 TEST ET GÉNÉRATION DES BULLETINS
echo ============================================================
echo.

py -c "import sys; sys.path.insert(0, 'src'); from database import ResultsDatabase; import logging; logging.basicConfig(level=logging.INFO); db = ResultsDatabase('data/resultats.db'); conn = db.get_connection(); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM notes_ue'); notes = cursor.fetchone()[0]; cursor.execute('SELECT COUNT(*) FROM bulletins_consolides'); bulletins = cursor.fetchone()[0]; cursor.execute('SELECT COUNT(*) FROM etudiants'); etudiants = cursor.fetchone()[0]; conn.close(); print(f'📊 Notes: {notes}'); print(f'📊 Bulletins: {bulletins}'); print(f'👥 Étudiants: {etudiants}'); print(''); print('🔄 Génération des bulletins...'); result = db.generer_bulletins_consolides(); print(f'✅ Résultat: {result}'); conn2 = db.get_connection(); cursor2 = conn2.cursor(); cursor2.execute('SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale > 0'); bulletins_valides = cursor2.fetchone()[0]; print(f'📊 Bulletins valides après génération: {bulletins_valides}'); conn2.close()"

echo.
echo ============================================================
echo.
pause
