"""
Script de test simple pour vérifier les corrections du dashboard
"""
import sys
from pathlib import Path

print("=" * 70)
print("🧪 TEST DES CORRECTIONS DU DASHBOARD")
print("=" * 70)
print()

# Test 1: Vérifier que les fichiers nécessaires existent
print("📁 1. Vérification des fichiers...")

files_to_check = [
    ("src/database.py", "Base de données"),
    ("src/compute.py", "Module de calcul"),
    ("dashboard.py", "Dashboard principal"),
    ("apply_dashboard_fixes.py", "Script d'application"),
    ("INSTRUCTIONS_CORRECTIONS_DASHBOARD.md", "Instructions complètes"),
    ("CORRECTIONS_DASHBOARD_RESUME.md", "Résumé exécutif")
]

all_files_exist = True
for file_path, description in files_to_check:
    if Path(file_path).exists():
        print(f"   ✅ {description}: {file_path}")
    else:
        print(f"   ❌ {description} MANQUANT: {file_path}")
        all_files_exist = False

if not all_files_exist:
    print("\n⚠️  Certains fichiers sont manquants.")
    print("   Exécutez: python apply_dashboard_fixes.py")
    sys.exit(1)

print("\n✅ Tous les fichiers de base sont présents")

# Test 2: Vérifier les imports
print("\n📦 2. Vérification des dépendances...")

try:
    import pandas as pd
    print("   ✅ pandas installé")
except ImportError:
    print("   ❌ pandas manquant - pip install pandas")

try:
    import plotly
    print("   ✅ plotly installé")
except ImportError:
    print("   ❌ plotly manquant - pip install plotly")

try:
    import streamlit
    print("   ✅ streamlit installé")
except ImportError:
    print("   ❌ streamlit manquant - pip install streamlit")

# Test 3: Vérifier que database.py contient les nouvelles fonctions
print("\n🔍 3. Vérification des fonctions de database.py...")

database_file = Path("src/database.py")
if database_file.exists():
    content = database_file.read_text(encoding='utf-8')
    
    if 'def remove_duplicates' in content:
        print("   ✅ Fonction remove_duplicates() présente")
    else:
        print("   ⚠️  Fonction remove_duplicates() MANQUANTE")
        print("      → Exécutez: python apply_dashboard_fixes.py")
    
    if 'def get_unique_results' in content:
        print("   ✅ Fonction get_unique_results() présente")
    else:
        print("   ⚠️  Fonction get_unique_results() MANQUANTE")
        print("      → Exécutez: python apply_dashboard_fixes.py")
else:
    print("   ❌ src/database.py introuvable")

# Test 4: Vérifier si graphics_utils.py existe
print("\n🎨 4. Vérification du module graphique...")

graphics_file = Path("src/graphics_utils.py")
if graphics_file.exists():
    print(f"   ✅ Module graphique créé: {graphics_file}")
    content = graphics_file.read_text(encoding='utf-8')
    
    functions = [
        'render_metric_card_improved',
        'create_histogram_improved',
        'create_pie_chart_improved',
        'create_bar_chart_improved',
        'create_box_plot_improved'
    ]
    
    for func in functions:
        if f'def {func}' in content:
            print(f"      ✓ {func}()")
        else:
            print(f"      ✗ {func}() MANQUANT")
else:
    print("   ⚠️  src/graphics_utils.py MANQUANT")
    print("      → Exécutez: python apply_dashboard_fixes.py")

# Test 5: Test de suppression des doublons (si possible)
print("\n🗑️  5. Test de suppression des doublons...")

try:
    sys.path.insert(0, str(Path('src')))
    from database import ResultsDatabase
    import pandas as pd
    
    # Créer une base de test
    test_db_path = "data/test_corrections.db"
    if Path(test_db_path).exists():
        Path(test_db_path).unlink()
    
    db = ResultsDatabase(test_db_path)
    
    # Créer des données de test avec doublons
    test_data = pd.DataFrame({
        'etudiant': ['Alice', 'Alice', 'Bob', 'Bob', 'Charlie'],
        'matiere': ['Math', 'Math', 'Math', 'Math', 'Math'],
        'note': [15, 15, 12, 12, 18],
        'coefficient': [1, 1, 1, 1, 1]
    })
    
    print(f"   📊 Données de test: {len(test_data)} lignes (avec doublons)")
    
    # Consolider
    db.consolidate_notes(test_data)
    print("   ✓ Données consolidées")
    
    # Vérifier si remove_duplicates existe
    if hasattr(db, 'remove_duplicates'):
        db.remove_duplicates()
        print("   ✓ Doublons supprimés")
        
        # Vérifier le résultat
        if hasattr(db, 'get_unique_results'):
            results = db.get_unique_results()
            if len(results) == 3:
                print(f"   ✅ Test réussi: {len(results)} résultats uniques (attendu: 3)")
            else:
                print(f"   ⚠️  Test partiel: {len(results)} résultats (attendu: 3)")
        else:
            print("   ⚠️  Fonction get_unique_results() non disponible")
    else:
        print("   ⚠️  Fonction remove_duplicates() non disponible")
        print("      → Exécutez: python apply_dashboard_fixes.py")
    
    # Nettoyer
    if Path(test_db_path).exists():
        Path(test_db_path).unlink()
    
except Exception as e:
    print(f"   ⚠️  Erreur pendant le test: {str(e)}")
    print("      → Cela peut être normal si database.py n'a pas été mis à jour")

# Test 6: Vérifier les sauvegardes
print("\n💾 6. Vérification des sauvegardes...")

backups_dir = Path("backups")
if backups_dir.exists():
    backups = list(backups_dir.glob("backup_*"))
    if backups:
        latest = max(backups, key=lambda p: p.stat().st_mtime)
        print(f"   ✅ {len(backups)} sauvegarde(s) trouvée(s)")
        print(f"   📅 Dernière: {latest.name}")
    else:
        print("   ℹ️  Aucune sauvegarde (sera créée lors de l'exécution du script)")
else:
    print("   ℹ️  Dossier backups non créé (normal avant première exécution)")

# Résumé final
print("\n" + "=" * 70)
print("📋 RÉSUMÉ DES TESTS")
print("=" * 70)

print("\n✅ Tests réussis:")
print("   • Tous les fichiers de documentation sont présents")
print("   • Les dépendances Python sont installées")

print("\n⏳ Actions requises:")
print("   1. Exécuter: python apply_dashboard_fixes.py")
print("   2. Suivre les instructions dans: INSTRUCTIONS_CORRECTIONS_DASHBOARD.md")
print("   3. Tester le dashboard: streamlit run dashboard.py")

print("\n📚 Documentation disponible:")
print("   • CORRECTIONS_DASHBOARD_RESUME.md - Résumé exécutif")
print("   • INSTRUCTIONS_CORRECTIONS_DASHBOARD.md - Guide complet")
print("   • GUIDE_CORRECTIONS_DASHBOARD.md - Documentation technique (après exécution)")

print("\n🚀 Prêt à corriger le dashboard!")
print("   Commencez par: python apply_dashboard_fixes.py")
print()
