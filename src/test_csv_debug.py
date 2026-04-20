"""
Script de diagnostic pour tester la lecture et le traitement du CSV
"""
import pandas as pd
import sys
from pathlib import Path

def test_csv_file(file_path):
    """Teste la lecture et l'analyse d'un fichier CSV"""
    
    print("=" * 80)
    print(f"DIAGNOSTIC DU FICHIER: {file_path}")
    print("=" * 80)
    
    # 1. Vérifier l'existence du fichier
    if not Path(file_path).exists():
        print(f"❌ ERREUR: Le fichier n'existe pas: {file_path}")
        return
    
    print(f"✓ Fichier trouvé: {file_path}")
    print(f"  Taille: {Path(file_path).stat().st_size} octets\n")
    
    # 2. Essayer différents séparateurs
    separators = ['\t', ',', ';', '|']
    separator_names = ['Tabulation', 'Virgule', 'Point-virgule', 'Pipe']
    
    best_df = None
    best_sep = None
    max_cols = 0
    
    print("ESSAI DES DIFFÉRENTS SÉPARATEURS:")
    print("-" * 80)
    
    for sep, name in zip(separators, separator_names):
        try:
            df = pd.read_csv(file_path, sep=sep, encoding='utf-8')
            n_cols = len(df.columns)
            n_rows = len(df)
            
            print(f"\n{name} ('{repr(sep)[1:-1]}'): {n_cols} colonnes, {n_rows} lignes")
            print(f"  Colonnes: {list(df.columns)[:5]}{'...' if n_cols > 5 else ''}")
            
            if n_cols > max_cols:
                max_cols = n_cols
                best_df = df
                best_sep = name
                
        except Exception as e:
            print(f"\n{name}: ❌ Erreur - {str(e)[:100]}")
    
    if best_df is None:
        print("\n❌ ERREUR: Impossible de lire le fichier avec les séparateurs testés")
        return
    
    print("\n" + "=" * 80)
    print(f"MEILLEUR SÉPARATEUR DÉTECTÉ: {best_sep}")
    print("=" * 80)
    
    df = best_df
    
    # 3. Analyser la structure
    print(f"\nSTRUCTURE DU DATAFRAME:")
    print(f"  - Nombre de lignes: {len(df)}")
    print(f"  - Nombre de colonnes: {len(df.columns)}")
    print(f"\nCOLONNES DÉTECTÉES:")
    for i, col in enumerate(df.columns, 1):
        dtype = df[col].dtype
        n_unique = df[col].nunique()
        n_nulls = df[col].isna().sum()
        print(f"  {i}. '{col}' - Type: {dtype}, Valeurs uniques: {n_unique}, NaN: {n_nulls}")
    
    # 4. Identifier les colonnes clés
    print("\n" + "=" * 80)
    print("IDENTIFICATION DES COLONNES CLÉS:")
    print("=" * 80)
    
    # Colonne étudiant
    etudiant_cols = [c for c in df.columns if any(k in str(c).lower() for k in ('nom', 'name', 'student', 'etudiant', 'prénom', 'prenom'))]
    print(f"\nColonnes 'ETUDIANT' possibles: {etudiant_cols if etudiant_cols else '❌ Aucune trouvée'}")
    
    # Colonne note
    note_cols = [c for c in df.columns if any(k in str(c).lower() for k in ('note', '/20', 'score', 'mark', 'grade'))]
    print(f"Colonnes 'NOTE' possibles: {note_cols if note_cols else '❌ Aucune trouvée'}")
    
    # Colonne matière
    matiere_cols = [c for c in df.columns if any(k in str(c).lower() for k in ('matiere', 'matière', 'subject', 'cours', 'module'))]
    print(f"Colonnes 'MATIERE' possibles: {matiere_cols if matiere_cols else '❌ Aucune trouvée'}")
    
    # Colonne coefficient
    coef_cols = [c for c in df.columns if any(k in str(c).lower() for k in ('coef', 'coefficient', 'weight', 'pond'))]
    print(f"Colonnes 'COEFFICIENT' possibles: {coef_cols if coef_cols else '❌ Aucune trouvée'}")
    
    # 5. Afficher un échantillon
    print("\n" + "=" * 80)
    print("ÉCHANTILLON DES DONNÉES (5 premières lignes):")
    print("=" * 80)
    print(df.head())
    
    # 6. Tester le calcul de moyenne
    print("\n" + "=" * 80)
    print("TEST DE CALCUL DES MOYENNES:")
    print("=" * 80)
    
    if etudiant_cols and note_cols:
        try:
            etudiant_col = etudiant_cols[0]
            note_col = note_cols[0]
            
            print(f"\nUtilisation de:")
            print(f"  - Colonne étudiant: '{etudiant_col}'")
            print(f"  - Colonne note: '{note_col}'")
            
            # Convertir en numérique
            df['note_numeric'] = pd.to_numeric(df[note_col], errors='coerce')
            df_clean = df[df['note_numeric'].notna()]
            
            print(f"\nNotes valides: {len(df_clean)}/{len(df)}")
            
            if len(df_clean) > 0:
                # Calculer moyennes
                moyennes = df_clean.groupby(etudiant_col)['note_numeric'].mean().round(2)
                
                print(f"\nMOYENNES CALCULÉES ({len(moyennes)} étudiants):")
                print(moyennes)
                
                print(f"\n✓ SUCCÈS: Calcul de moyenne réussi!")
            else:
                print("\n❌ ERREUR: Aucune note valide pour le calcul")
                
        except Exception as e:
            print(f"\n❌ ERREUR lors du calcul: {e}")
            import traceback
            print(traceback.format_exc())
    else:
        print("\n⚠️ ATTENTION: Colonnes nécessaires non identifiées")
    
    # 7. Recommandations
    print("\n" + "=" * 80)
    print("RECOMMANDATIONS:")
    print("=" * 80)
    
    recommendations = []
    
    if not etudiant_cols:
        recommendations.append("❌ Ajouter une colonne identifiant l'étudiant (nom, prénom, etc.)")
    
    if not note_cols:
        recommendations.append("❌ Ajouter une colonne avec les notes")
    
    if not matiere_cols:
        recommendations.append("⚠️ Considérer l'ajout d'une colonne 'matière' si vous avez plusieurs matières")
    
    if not coef_cols:
        recommendations.append("💡 Optionnel: Ajouter une colonne 'coefficient' pour les moyennes pondérées")
    
    if recommendations:
        for rec in recommendations:
            print(f"  {rec}")
    else:
        print("  ✓ Structure du fichier semble correcte!")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # Chercher un fichier dans data/
        data_dirs = [Path("data"), Path("../data"), Path("./")]
        file_path = None
        
        for d in data_dirs:
            if d.exists():
                csv_files = list(d.glob("*.csv"))
                if csv_files:
                    file_path = str(csv_files[0])
                    break
        
        if not file_path:
            print("Usage: python test_csv_debug.py <chemin_fichier.csv>")
            print("\nOu placez un fichier CSV dans le dossier 'data/'")
            sys.exit(1)
    
    test_csv_file(file_path)