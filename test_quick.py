"""
Script de test rapide pour vérifier les corrections
"""
import sys
from pathlib import Path

# Ajouter src au path
src_dir = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_dir))

print("="*60)
print("TEST DES CORRECTIONS")
print("="*60)

# Test 1: Import des modules
print("\n1. Test d'import des modules...")
try:
    from extract import MoodleExtractor
    from compute import PerformanceCalculator
    print("✅ Modules importés avec succès")
except Exception as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

# Test 2: Vérifier les fichiers
print("\n2. Vérification des fichiers dans data/...")
data_folder = Path("data")
if not data_folder.exists():
    print("❌ Dossier data/ introuvable")
    sys.exit(1)

files = list(data_folder.glob("*.csv")) + list(data_folder.glob("*.xlsx"))
if not files:
    print("⚠️ Aucun fichier de test trouvé dans data/")
    print("💡 Placez un fichier CSV ou Excel dans data/ pour tester")
else:
    print(f"✅ {len(files)} fichier(s) trouvé(s)")
    for f in files[:3]:
        print(f"   - {f.name}")

# Test 3: Test d'extraction simple
if files:
    print(f"\n3. Test d'extraction sur {files[0].name}...")
    try:
        extractor = MoodleExtractor(str(files[0]))
        df = extractor.extract_notes()
        
        if df is not None and len(df) > 0:
            print(f"✅ Extraction réussie: {len(df)} lignes, {len(df.columns)} colonnes")
            print(f"   Colonnes: {list(df.columns[:5])}")
        else:
            print("⚠️ Extraction retourne un DataFrame vide")
            
    except Exception as e:
        print(f"❌ Erreur d'extraction: {e}")
        import traceback
        traceback.print_exc()

    # Test 4: Test de nettoyage
    if df is not None and len(df) > 0:
        print(f"\n4. Test de nettoyage des données...")
        try:
            df_clean = extractor.clean_data(df)
            
            if df_clean is not None and len(df_clean) > 0:
                print(f"✅ Nettoyage réussi: {len(df_clean)} lignes valides")
                print(f"   Colonnes: {list(df_clean.columns)}")
            else:
                print("⚠️ Nettoyage retourne un DataFrame vide")
                print("💡 Vérifiez que le fichier a des colonnes 'nom' et 'note'")
                
        except Exception as e:
            print(f"❌ Erreur de nettoyage: {e}")
            import traceback
            traceback.print_exc()

        # Test 5: Test de calcul
        if df_clean is not None and len(df_clean) > 0:
            print(f"\n5. Test de calcul des moyennes...")
            try:
                # Ajouter matière si absente
                if 'matiere' not in df_clean.columns:
                    df_clean['matiere'] = 'Test'
                
                coefficients = {matiere: 1.0 for matiere in df_clean['matiere'].unique()}
                calculator = PerformanceCalculator(coefficients)
                moyennes = calculator.calculate_weighted_average(df_clean)
                
                if moyennes is not None and len(moyennes) > 0:
                    print(f"✅ Calcul réussi: {len(moyennes)} étudiants")
                    print(f"   Colonnes: {list(moyennes.columns)}")
                    if len(moyennes) > 0:
                        print(f"   Exemple: {moyennes.iloc[0].to_dict()}")
                else:
                    print("⚠️ Calcul retourne un DataFrame vide")
                    
            except Exception as e:
                print(f"❌ Erreur de calcul: {e}")
                import traceback
                traceback.print_exc()

# Résumé
print("\n" + "="*60)
print("RÉSUMÉ DU TEST")
print("="*60)
print("✅ Les modules se chargent correctement")
if files:
    print("✅ Des fichiers de test sont disponibles")
    print("\n💡 Pour un test complet, lancez:")
    print("   python test_file_import.py")
else:
    print("⚠️ Aucun fichier de test disponible")
    print("\n💡 Placez un fichier CSV ou Excel dans data/ et relancez")

print("\n✅ TEST TERMINÉ")
print("="*60)
