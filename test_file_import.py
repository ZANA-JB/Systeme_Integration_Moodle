"""
Script de test pour vérifier l'import des fichiers
"""
import sys
from pathlib import Path

# Ajouter src au path
src_dir = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_dir))

from extract import MoodleExtractor
from compute import PerformanceCalculator
import pandas as pd

def test_file_import(file_path):
    """Teste l'import d'un fichier"""
    print(f"\n{'='*60}")
    print(f"TEST D'IMPORT: {Path(file_path).name}")
    print(f"{'='*60}\n")
    
    # Vérifier l'existence du fichier
    if not Path(file_path).exists():
        print(f"❌ ERREUR: Le fichier n'existe pas: {file_path}")
        return False
    
    # Vérifier la taille
    file_size = Path(file_path).stat().st_size
    print(f"📄 Fichier: {Path(file_path).name}")
    print(f"📊 Taille: {file_size} octets ({file_size / 1024:.2f} Ko)")
    
    if file_size == 0:
        print(f"❌ ERREUR: Le fichier est vide (0 octets)")
        return False
    
    print(f"✅ Fichier valide\n")
    
    # Tester l'extraction
    print("🔄 Étape 1: Extraction des données...")
    try:
        extractor = MoodleExtractor(file_path)
        df = extractor.extract_notes()
        
        if df is None:
            print("❌ ERREUR: Extraction échouée - DataFrame None")
            return False
        
        if len(df) == 0:
            print("❌ ERREUR: Extraction échouée - DataFrame vide")
            return False
        
        print(f"✅ Extraction réussie: {len(df)} lignes, {len(df.columns)} colonnes")
        print(f"📋 Colonnes détectées: {list(df.columns)[:5]}...")
        
    except Exception as e:
        print(f"❌ ERREUR lors de l'extraction: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Tester le nettoyage
    print("\n🔄 Étape 2: Nettoyage des données...")
    try:
        df_clean = extractor.clean_data(df)
        
        if df_clean is None:
            print("❌ ERREUR: Nettoyage échoué - DataFrame None")
            return False
        
        if len(df_clean) == 0:
            print("❌ ERREUR: Nettoyage échoué - DataFrame vide après nettoyage")
            return False
        
        print(f"✅ Nettoyage réussi: {len(df_clean)} lignes valides")
        
        # Vérifier les colonnes essentielles
        required_cols = ['etudiant', 'note']
        missing_cols = [col for col in required_cols if col not in df_clean.columns]
        
        if missing_cols:
            print(f"⚠️ ATTENTION: Colonnes manquantes: {missing_cols}")
            print(f"   Colonnes disponibles: {list(df_clean.columns)}")
        else:
            print(f"✅ Colonnes essentielles présentes: {required_cols}")
        
        # Afficher un échantillon
        print(f"\n📊 Échantillon des données (3 premières lignes):")
        print(df_clean.head(3).to_string())
        
    except Exception as e:
        print(f"❌ ERREUR lors du nettoyage: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Tester le calcul des moyennes
    print("\n🔄 Étape 3: Calcul des moyennes...")
    try:
        # Ajouter matière si absente
        if 'matiere' not in df_clean.columns:
            df_clean['matiere'] = Path(file_path).stem
            print(f"💡 Matière ajoutée automatiquement: {Path(file_path).stem}")
        
        # Calculer
        coefficients = {matiere: 1.0 for matiere in df_clean['matiere'].unique()}
        calculator = PerformanceCalculator(coefficients)
        moyennes = calculator.calculate_weighted_average(df_clean)
        
        if moyennes is None or len(moyennes) == 0:
            print("❌ ERREUR: Calcul des moyennes échoué")
            return False
        
        print(f"✅ Calcul réussi: {len(moyennes)} étudiants")
        print(f"📊 Moyenne de la classe: {moyennes['moyenne_generale'].mean():.2f}/20")
        print(f"📊 Note max: {moyennes['moyenne_generale'].max():.2f}/20")
        print(f"📊 Note min: {moyennes['moyenne_generale'].min():.2f}/20")
        
        # Calculer les indicateurs
        indicators = calculator.calculate_performance_indicators(df_clean)
        print(f"\n📈 Indicateurs:")
        print(f"   - Nombre d'étudiants: {indicators['nombre_etudiants']}")
        print(f"   - Moyenne classe: {indicators['moyenne_classe']:.2f}/20")
        print(f"   - Taux de réussite: {indicators['taux_reussite']:.1f}%")
        
    except Exception as e:
        print(f"❌ ERREUR lors du calcul: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print(f"\n{'='*60}")
    print("✅ TEST RÉUSSI - Fichier importé avec succès!")
    print(f"{'='*60}\n")
    return True


def main():
    """Teste tous les fichiers du dossier data"""
    data_folder = Path(__file__).parent / "data"
    
    print("\n" + "="*60)
    print("TEST D'IMPORT DES FICHIERS - PROJET MOODLE AUTO")
    print("="*60)
    
    if not data_folder.exists():
        print(f"❌ ERREUR: Dossier data/ non trouvé: {data_folder}")
        return
    
    # Trouver tous les fichiers CSV et Excel
    files = list(data_folder.glob("*.csv")) + list(data_folder.glob("*.xlsx")) + list(data_folder.glob("*.xls"))
    
    if not files:
        print(f"⚠️ Aucun fichier CSV/Excel trouvé dans {data_folder}")
        return
    
    print(f"\n📁 {len(files)} fichier(s) trouvé(s) dans data/\n")
    
    results = {}
    for file_path in files:
        success = test_file_import(str(file_path))
        results[file_path.name] = success
    
    # Résumé
    print("\n" + "="*60)
    print("RÉSUMÉ DES TESTS")
    print("="*60 + "\n")
    
    for filename, success in results.items():
        status = "✅ RÉUSSI" if success else "❌ ÉCHOUÉ"
        print(f"{status} - {filename}")
    
    total = len(results)
    passed = sum(1 for s in results.values() if s)
    print(f"\n📊 Résultat: {passed}/{total} fichier(s) importé(s) avec succès")
    
    if passed == total:
        print("\n🎉 Tous les tests sont passés!")
    else:
        print(f"\n⚠️ {total - passed} test(s) échoué(s)")


if __name__ == "__main__":
    main()
