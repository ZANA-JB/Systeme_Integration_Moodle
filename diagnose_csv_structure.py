"""
Script de diagnostic pour analyser la structure d'un fichier CSV
"""
import pandas as pd
import sys
from pathlib import Path

def diagnose_csv(file_path):
    """Analyse un fichier CSV et affiche sa structure"""
    print("\n" + "="*70)
    print(f"📋 DIAGNOSTIC DU FICHIER: {Path(file_path).name}")
    print("="*70)
    
    # Vérifier l'existence
    if not Path(file_path).exists():
        print(f"❌ Le fichier n'existe pas: {file_path}")
        return
    
    # Taille du fichier
    size = Path(file_path).stat().st_size
    print(f"\n📊 Taille du fichier: {size} octets ({size/1024:.2f} Ko)")
    
    # Lire les premières lignes brutes
    print("\n📄 PREMIÈRES LIGNES BRUTES:")
    print("-" * 70)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i >= 5:
                    break
                print(f"Ligne {i+1}: {line[:200]}")  # Afficher max 200 caractères
    except UnicodeDecodeError:
        print("⚠️  Encodage UTF-8 échoué, essai latin-1...")
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                for i, line in enumerate(f):
                    if i >= 5:
                        break
                    print(f"Ligne {i+1}: {line[:200]}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    # Détecter le séparateur
    print("\n🔍 DÉTECTION DU SÉPARATEUR:")
    print("-" * 70)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            
            separateurs = {
                'Virgule (,)': first_line.count(','),
                'Point-virgule (;)': first_line.count(';'),
                'Tabulation (\\t)': first_line.count('\t'),
                'Pipe (|)': first_line.count('|')
            }
            
            for sep_name, count in separateurs.items():
                print(f"  {sep_name}: {count} occurrences")
            
            # Trouver le plus probable
            best_sep = max(separateurs.items(), key=lambda x: x[1])
            if best_sep[1] > 0:
                print(f"\n✅ Séparateur le plus probable: {best_sep[0]} ({best_sep[1]} occurrences)")
                sep_char = ',' if ',' in best_sep[0] else ';' if ';' in best_sep[0] else '\t' if '\\t' in best_sep[0] else '|'
            else:
                print("\n⚠️  Aucun séparateur standard détecté")
                sep_char = ','
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sep_char = ','
    
    # Essayer de lire avec pandas
    print("\n📊 LECTURE AVEC PANDAS:")
    print("-" * 70)
    
    encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
    separators = [sep_char, ',', ';', '\t', '|']
    
    df = None
    success_params = None
    
    for enc in encodings:
        for sep in separators:
            try:
                df_test = pd.read_csv(file_path, encoding=enc, sep=sep, engine='python')
                if df_test is not None and len(df_test.columns) > 1:
                    df = df_test
                    success_params = (enc, sep)
                    break
            except:
                continue
        if df is not None:
            break
    
    if df is not None:
        print(f"✅ Lecture réussie!")
        print(f"   Encodage: {success_params[0]}")
        print(f"   Séparateur: {repr(success_params[1])}")
        print(f"   Lignes: {len(df)}")
        print(f"   Colonnes: {len(df.columns)}")
        
        print("\n📋 COLONNES DÉTECTÉES:")
        print("-" * 70)
        for i, col in enumerate(df.columns, 1):
            dtype = df[col].dtype
            non_null = df[col].notna().sum()
            print(f"  {i}. '{col}' ({dtype}) - {non_null}/{len(df)} valeurs non-nulles")
        
        print("\n📊 APERÇU DES DONNÉES:")
        print("-" * 70)
        print(df.head(5).to_string())
        
        # Analyser les colonnes pour notes
        print("\n🔍 ANALYSE POUR CALCUL DE MOYENNES:")
        print("-" * 70)
        
        # Chercher colonne étudiant
        student_cols = [c for c in df.columns if any(kw in str(c).lower() for kw in ['nom', 'prenom', 'name', 'student', 'etudiant'])]
        if student_cols:
            print(f"✅ Colonnes étudiant trouvées: {student_cols}")
        else:
            print("❌ Aucune colonne étudiant détectée")
        
        # Chercher colonnes numériques (notes potentielles)
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            print(f"✅ Colonnes numériques (notes potentielles): {numeric_cols}")
            for col in numeric_cols:
                min_val = df[col].min()
                max_val = df[col].max()
                mean_val = df[col].mean()
                print(f"   - {col}: min={min_val:.2f}, max={max_val:.2f}, moyenne={mean_val:.2f}")
        else:
            print("⚠️  Aucune colonne numérique détectée")
            print("   Les notes doivent être dans des colonnes numériques séparées")
        
        # Chercher colonnes avec des valeurs qui ressemblent à des notes
        print("\n🔍 Recherche de notes dans les colonnes texte:")
        for col in df.columns:
            if df[col].dtype == 'object':
                # Essayer de convertir en numérique
                test_numeric = pd.to_numeric(df[col].str.replace(',', '.'), errors='coerce')
                if test_numeric.notna().sum() > len(df) * 0.5:  # Si >50% sont numériques
                    min_val = test_numeric.min()
                    max_val = test_numeric.max()
                    if 0 <= min_val <= 20 and 0 <= max_val <= 20:
                        print(f"   ✅ '{col}' contient des notes (0-20): min={min_val:.2f}, max={max_val:.2f}")
        
    else:
        print("❌ Impossible de lire le fichier avec les paramètres testés")
        print("\n💡 SUGGESTIONS:")
        print("  - Vérifiez que le fichier contient des données")
        print("  - Ouvrez le fichier avec un éditeur de texte pour voir sa structure")
        print("  - Assurez-vous qu'il contient des colonnes séparées")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    # Fichier par défaut
    default_file = Path("data/examens_test.csv")
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    elif default_file.exists():
        file_path = str(default_file)
    else:
        print("Usage: python diagnose_csv_structure.py [chemin_fichier.csv]")
        print("\nOu placez votre fichier dans data/examens_test.csv")
        sys.exit(1)
    
    diagnose_csv(file_path)
