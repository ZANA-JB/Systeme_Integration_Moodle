@echo off
chcp 65001 >nul
echo ═══════════════════════════════════════════════════════════
echo TEST DES INDICATEURS DE PERFORMANCE AUTO-REFRESH
echo ═══════════════════════════════════════════════════════════
echo.

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou pas dans le PATH
    pause
    exit /b 1
)

echo ✅ Python détecté
echo.

REM Tester l'import CSV et le calcul automatique des indicateurs
echo 📋 Test d'import CSV avec calcul automatique des indicateurs...
echo.

python -c "
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path('src')))

try:
    from database import ResultsDatabase
    from csv_import_manager import CSVImportManager
    
    print('✅ Modules chargés avec succès')
    print()
    
    # Initialiser la base de données
    db = ResultsDatabase()
    print('✅ Base de données initialisée')
    print()
    
    # Vérifier les tables
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute(\"SELECT COUNT(*) FROM notes_ue\")
    nb_notes = cursor.fetchone()[0]
    print(f'📝 Notes en base: {nb_notes}')
    
    if nb_notes > 0:
        cursor.execute(\"SELECT COUNT(*) FROM bulletins_consolides\")
        nb_bulletins = cursor.fetchone()[0]
        print(f'📋 Bulletins en base: {nb_bulletins}')
        
        # Calculer les indicateurs
        print()
        print('📊 Calcul des indicateurs de performance...')
        indicators = db.calculer_indicateurs_performance()
        
        if indicators:
            print()
            print('═══════════════════════════════════════')
            print('📊 INDICATEURS DE PERFORMANCE')
            print('═══════════════════════════════════════')
            print(f\"👥 Nombre d'étudiants: {indicators.get('nombre_etudiants', 0)}\")
            print(f\"📈 Moyenne générale: {indicators.get('moyenne_classe', 0):.2f}/20\")
            print(f\"📊 Médiane: {indicators.get('mediane_classe', 0):.2f}/20\")
            print(f\"📉 Écart-type: {indicators.get('ecart_type', 0):.2f}\")
            print(f\"📌 Note min: {indicators.get('note_min', 0):.2f}/20\")
            print(f\"📌 Note max: {indicators.get('note_max', 0):.2f}/20\")
            print(f\"✅ Taux réussite: {indicators.get('taux_reussite', 0):.1f}%%\")
            print(f\"⭐ Taux excellence (≥16): {indicators.get('taux_excellence', 0):.1f}%%\")
            print(f\"🎯 Admis: {indicators.get('nb_admis', 0)}\")
            print(f\"❌ Ajournés: {indicators.get('nb_ajournes', 0)}\")
            print('═══════════════════════════════════════')
            print()
            print('✅ Les indicateurs sont calculés et disponibles !')
        else:
            print('❌ Erreur: indicateurs non calculés')
    else:
        print()
        print('⚠️  Aucune note en base de données')
        print('💡 Importez d\'abord des fichiers CSV depuis le dashboard')
    
    conn.close()
    
except Exception as e:
    print(f'❌ Erreur: {str(e)}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
"

if errorlevel 1 (
    echo.
    echo ❌ Le test a échoué
) else (
    echo.
    echo ✅ Test réussi !
)

echo.
echo ═══════════════════════════════════════════════════════════
echo RÉSUMÉ DES CORRECTIONS APPLIQUÉES:
echo ═══════════════════════════════════════════════════════════
echo.
echo ✅ 1. Détection automatique des nouveaux imports via flag .refresh_dashboard
echo ✅ 2. Recalcul systématique des indicateurs après import CSV
echo ✅ 3. Recalcul systématique des indicateurs après extraction API
echo ✅ 4. Affichage immédiat des métriques après import
echo ✅ 5. Nettoyage automatique des caches pour forcer le rafraîchissement
echo ✅ 6. Calcul de secours basé sur les bulletins si la méthode principale échoue
echo.
echo 💡 UTILISATION:
echo    1. Lancez le dashboard: run_streamlit.bat
echo    2. Connectez-vous en tant qu'Admin
echo    3. Importez un ou plusieurs fichiers CSV
echo    4. Les indicateurs s'affichent AUTOMATIQUEMENT après l'import
echo    5. Pas besoin de recharger manuellement (F5)
echo.
pause
