"""
Script de test pour vérifier les imports et corrections
"""
import sys
from pathlib import Path

def test_imports():
    """Teste tous les imports nécessaires"""
    print("\n" + "="*70)
    print("🧪 TEST DES IMPORTS ET CORRECTIONS")
    print("="*70 + "\n")
    
    errors = []
    warnings = []
    success = []
    
    # Test 1: Module schedule
    print("Test 1: Module schedule...")
    try:
        import schedule
        success.append("✅ Module schedule présent")
    except ImportError:
        errors.append("❌ Module schedule manquant")
        print("   → Installer avec: pip install schedule")
    
    # Test 2: Imports depuis src/
    print("\nTest 2: Modules src/...")
    src_path = Path(__file__).parent / 'src'
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
    
    modules_src = ['extract', 'compute', 'report', 'auth', 'database']
    for module in modules_src:
        try:
            __import__(module)
            success.append(f"✅ Module {module} OK")
        except ImportError as e:
            errors.append(f"❌ Module {module} manquant: {str(e)}")
        except Exception as e:
            warnings.append(f"⚠️  Module {module} chargé avec avertissement: {str(e)}")
    
    # Test 3: Dashboard.py existe et contient main()
    print("\nTest 3: Dashboard.py...")
    dashboard_path = Path(__file__).parent / 'dashboard.py'
    if dashboard_path.exists():
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'def main(' in content:
                success.append("✅ dashboard.py avec fonction main() trouvé")
            else:
                errors.append("❌ Fonction main() non trouvée dans dashboard.py")
    else:
        errors.append("❌ dashboard.py non trouvé")
    
    # Test 4: main.py existe
    print("\nTest 4: src/main.py...")
    main_path = Path(__file__).parent / 'src' / 'main.py'
    if main_path.exists():
        success.append("✅ src/main.py trouvé")
        
        # Vérifier que l'import du dashboard est correct
        with open(main_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'from dashboard import main as dashboard_main' in content:
                success.append("✅ Import dashboard dans main.py correct")
            else:
                warnings.append("⚠️  Import dashboard dans main.py peut-être incorrect")
    else:
        errors.append("❌ src/main.py non trouvé")
    
    # Test 5: Vérifier la base de données
    print("\nTest 5: Base de données...")
    db_path = Path(__file__).parent / 'data' / 'resultats.db'
    if db_path.exists():
        success.append("✅ Base de données resultats.db existe")
        
        # Vérifier les tables
        try:
            import sqlite3
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            required_tables = ['utilisateurs', 'etudiants', 'examens', 'quartiles_examens']
            missing_tables = [t for t in required_tables if t not in tables]
            
            if not missing_tables:
                success.append(f"✅ Toutes les tables requises présentes ({len(tables)} tables)")
            else:
                warnings.append(f"⚠️  Tables manquantes: {', '.join(missing_tables)}")
        except Exception as e:
            warnings.append(f"⚠️  Erreur vérification BDD: {str(e)}")
    else:
        warnings.append("⚠️  Base de données non initialisée (normal en première installation)")
    
    # Test 6: Fichier de corrections
    print("\nTest 6: Scripts de corrections...")
    correction_script = Path(__file__).parent / 'appliquer_corrections.py'
    if correction_script.exists():
        success.append("✅ Script appliquer_corrections.py présent")
    else:
        warnings.append("⚠️  Script de corrections non trouvé")
    
    # Test 7: Dossier data/
    print("\nTest 7: Structure des dossiers...")
    data_dir = Path(__file__).parent / 'data'
    output_dir = Path(__file__).parent / 'output'
    src_dir = Path(__file__).parent / 'src'
    
    for dir_path, dir_name in [(data_dir, 'data'), (output_dir, 'output'), (src_dir, 'src')]:
        if dir_path.exists():
            success.append(f"✅ Dossier {dir_name}/ existe")
        else:
            warnings.append(f"⚠️  Dossier {dir_name}/ manquant")
    
    # Résumé
    print("\n" + "="*70)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*70 + "\n")
    
    if success:
        print("✅ SUCCÈS :")
        for msg in success:
            print(f"   {msg}")
    
    if warnings:
        print("\n⚠️  AVERTISSEMENTS :")
        for msg in warnings:
            print(f"   {msg}")
    
    if errors:
        print("\n❌ ERREURS :")
        for msg in errors:
            print(f"   {msg}")
    
    print("\n" + "="*70)
    
    if errors:
        print("❌ DES ERREURS ONT ÉTÉ DÉTECTÉES")
        print("\n🔧 Actions recommandées :")
        if any('schedule' in e for e in errors):
            print("   • Installer schedule: pip install schedule")
        if any('dashboard' in e.lower() for e in errors):
            print("   • Vérifier que dashboard.py existe à la racine")
        if any('module' in e.lower() for e in errors):
            print("   • Installer les dépendances: pip install -r requirements.txt")
    elif warnings:
        print("⚠️  QUELQUES AVERTISSEMENTS")
        print("   Le système devrait fonctionner mais vérifiez les points ci-dessus")
    else:
        print("✅ TOUS LES TESTS SONT PASSÉS !")
        print("   Le système est prêt à être utilisé")
    
    print("="*70 + "\n")
    
    return len(errors) == 0


def test_import_dashboard():
    """Teste spécifiquement l'import du dashboard"""
    print("\n" + "="*70)
    print("🧪 TEST IMPORT DASHBOARD")
    print("="*70 + "\n")
    
    try:
        # Ajouter le dossier parent au path
        parent_dir = Path(__file__).parent
        if str(parent_dir) not in sys.path:
            sys.path.insert(0, str(parent_dir))
        
        # Ajouter src au path
        src_dir = parent_dir / 'src'
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        
        print("Import de dashboard.main...")
        from dashboard import main as dashboard_main
        print("✅ Import réussi !")
        
        print(f"\nFonction importée : {dashboard_main}")
        print(f"Type : {type(dashboard_main)}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Erreur d'import : {str(e)}")
        print("\n🔧 Vérifiez que :")
        print("   • dashboard.py existe à la racine du projet")
        print("   • dashboard.py contient 'def main():'")
        print("   • Tous les modules src/ sont présents")
        return False
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*20 + "TEST COMPLET DU SYSTÈME" + " "*25 + "║")
    print("╚" + "="*68 + "╝")
    
    # Tests des imports
    imports_ok = test_imports()
    
    # Test spécifique dashboard
    dashboard_ok = test_import_dashboard()
    
    # Résultat final
    print("\n" + "="*70)
    if imports_ok and dashboard_ok:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
        print("\n✅ Vous pouvez maintenant :")
        print("   1. Lancer l'application: DEMARRAGE_PRODUCTION.bat")
        print("   2. Appliquer les corrections: python appliquer_corrections.py")
        print("="*70 + "\n")
        sys.exit(0)
    else:
        print("⚠️  CERTAINS TESTS ONT ÉCHOUÉ")
        print("\n🔧 Corrigez les erreurs ci-dessus avant de continuer")
        print("="*70 + "\n")
        sys.exit(1)
