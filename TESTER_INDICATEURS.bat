@echo off
chcp 65001 >nul
echo ================================================================
echo DIAGNOSTIC COMPLET DES INDICATEURS
echo ================================================================
echo.

python -c "import sys; sys.path.insert(0, 'src'); from database import ResultsDatabase; db = ResultsDatabase(); print('✅ Connexion BD OK'); print(); conn = db.get_connection(); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM notes_ue'); nb_notes = cursor.fetchone()[0]; print(f'📝 Notes en base: {nb_notes}'); cursor.execute('SELECT COUNT(*) FROM bulletins_consolides'); nb_bulletins = cursor.fetchone()[0]; print(f'📋 Bulletins totaux: {nb_bulletins}'); cursor.execute('SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0'); bulletins_valides = cursor.fetchone()[0]; print(f'✅ Bulletins avec moyennes: {bulletins_valides}'); print(); if nb_notes > 0 and bulletins_valides == 0: print('⚠️  Les notes existent mais pas de bulletins valides'); print('🔄 Génération des bulletins...'); conn.close(); result = db.generer_bulletins_consolides(); print(f\"✅ {result.get('bulletins_generes', 0)} bulletins générés\"); print(); conn = db.get_connection(); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale > 0'); bulletins_valides = cursor.fetchone()[0]; print(f'📊 Bulletins valides après génération: {bulletins_valides}'); if bulletins_valides > 0: cursor.execute('SELECT etudiant_id, moyenne_generale, mention FROM bulletins_consolides WHERE moyenne_generale > 0 LIMIT 3'); exemples = cursor.fetchall(); print('📋 Exemples:'); for ex in exemples: print(f'   Étudiant {ex[0]}: {ex[1]:.2f}/20 - {ex[2]}'); conn.close(); print(); print('📊 Calcul des indicateurs...'); indicators = db.calculer_indicateurs_performance(); print(); if indicators and indicators.get('nombre_etudiants', 0) > 0: print('✅ INDICATEURS CALCULÉS !'); print(f\"👥 Étudiants: {indicators['nombre_etudiants']}\"); print(f\"📈 Moyenne: {indicators['moyenne_classe']:.2f}/20\"); print(f\"✅ Taux réussite: {indicators['taux_reussite']:.1f}%%\"); else: print('❌ Indicateurs vides'); print('💡 Vérifiez les logs ci-dessus')"

echo.
echo ================================================================
echo.
pause
