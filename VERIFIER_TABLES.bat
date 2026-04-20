@echo off
echo ============================================================
echo VERIFICATION DES TABLES DE BASE DE DONNEES
echo ============================================================
echo.

cd src

python -c "import sqlite3; conn = sqlite3.connect('data/resultats.db'); cursor = conn.cursor(); cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\" ORDER BY name'); tables = cursor.fetchall(); print('\nTables disponibles:'); [print(f'  ✓ {t[0]}') for t in tables]; print(f'\nTotal: {len(tables)} tables'); bulletins = any('bulletins_consolides' in t for t in tables); indicateurs = any('indicateurs_performance' in t for t in tables); print('\n' + '='*60); print('VERIFICATION:'); print('  Bulletins consolidés:', '✅ OUI' if bulletins else '❌ NON'); print('  Indicateurs performance:', '✅ OUI' if indicateurs else '❌ NON'); print('='*60); conn.close()"

echo.
echo ============================================================
echo.
echo Si les tables manquent, executez: CREER_TABLES.bat
echo.
pause
