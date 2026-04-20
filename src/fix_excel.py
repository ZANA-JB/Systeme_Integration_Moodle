"""
Script pour diagnostiquer et réparer un fichier Excel corrompu
À exécuter depuis src/ : python fix_excel.py
"""
import pandas as pd
from pathlib import Path
import os

print("=" * 70)
print("🔧 DIAGNOSTIC ET RÉPARATION DU FICHIER EXCEL")
print("=" * 70)

# Chemin du fichier
script_dir = Path(__file__).resolve().parent
file_path = script_dir.parent / "data" / "examens.xlsx"

print(f"\n📄 Fichier analysé : {file_path}")
print(f"   Existe : {'✅ OUI' if file_path.exists() else '❌ NON'}")

if not file_path.exists():
    print("\n❌ Le fichier n'existe pas !")
    exit(1)

# Analyser la signature du fichier
print(f"\n🔍 Analyse de la signature du fichier...")
with open(file_path, 'rb') as f:
    header = f.read(512)
    
    print(f"   Premiers octets : {header[:8].hex()}")
    
    # Vérifier le type réel
    is_zip = header[:2] == b'PK'
    is_ole = header[:4] == b'\xd0\xcf\x11\xe0'
    is_csv = all(32 <= b < 127 or b in [9, 10, 13] for b in header[:100])
    
    print(f"\n📋 Type détecté :")
    print(f"   {'✅' if is_zip else '❌'} Format ZIP (Excel .xlsx moderne)")
    print(f"   {'✅' if is_ole else '❌'} Format OLE (Excel .xls ancien)")
    print(f"   {'✅' if is_csv else '❌'} Format texte (CSV déguisé)")

# Taille du fichier
file_size = file_path.stat().st_size
print(f"\n📦 Taille : {file_size / 1024:.2f} KB ({file_size} octets)")

# Tentatives de lecture
print(f"\n🧪 Tentatives de lecture...")

methods = [
    ("CSV (auto-detect)", lambda: pd.read_csv(file_path, sep=None, engine='python')),
    ("CSV (virgule)", lambda: pd.read_csv(file_path, sep=',')),
    ("CSV (point-virgule)", lambda: pd.read_csv(file_path, sep=';')),
    ("CSV (tabulation)", lambda: pd.read_csv(file_path, sep='\t')),
    ("Excel openpyxl", lambda: pd.read_excel(file_path, engine='openpyxl')),
    ("Excel xlrd", lambda: pd.read_excel(file_path, engine='xlrd')),
    # Forcer explicitement openpyxl pour la tentative "auto"
    ("Excel openpyxl (fallback)", lambda: pd.read_excel(file_path, engine='openpyxl')),
]

successful_method = None
df = None

for method_name, method_func in methods:
    try:
        print(f"\n   Essai : {method_name}...", end=" ")
        df_test = method_func()
        print(f"✅ SUCCÈS ({len(df_test)} lignes, {len(df_test.columns)} colonnes)")
        
        if df is None:  # Garder la première méthode qui fonctionne
            df = df_test
            successful_method = method_name
        
    except Exception as e:
        print(f"❌ Échec : {str(e)[:50]}...")

# Résultat
if df is not None:
    print(f"\n{'=' * 70}")
    print(f"✅ FICHIER LU AVEC SUCCÈS")
    print(f"{'=' * 70}")
    print(f"🎯 Méthode utilisée : {successful_method}")
    print(f"📊 Dimensions : {len(df)} lignes × {len(df.columns)} colonnes")
    print(f"\n📋 Colonnes détectées :")
    for col in df.columns:
        print(f"   • {col}")
    
    print(f"\n📊 Aperçu des premières lignes :")
    print(df.head())
    
    # Proposer de réparer le fichier
    print(f"\n{'=' * 70}")
    print(f"🔧 RÉPARATION DU FICHIER")
    print(f"{'=' * 70}")
    
    # Créer une copie propre
    backup_path = file_path.with_suffix('.xlsx.backup')
    # si le fichier est réellement lu comme CSV, on génèrera un .csv réparé
    new_path = file_path.with_stem(file_path.stem + '_repare')
    
    print(f"\n📁 Création d'une sauvegarde : {backup_path.name}")
    import shutil
    shutil.copy2(file_path, backup_path)
    print(f"   ✅ Sauvegarde créée")
    
    print(f"\n📁 Création d'un nouveau fichier propre : {new_path.name}")
    try:
        if successful_method and successful_method.lower().startswith("csv"):
            # le fichier lu est en réalité un CSV -> sauvegarder en .csv réparé
            target_csv = file_path.with_suffix('.csv')
            if target_csv.exists():
                # éviter d'écraser : créer un fichier réparé avec suffixe
                target_csv = file_path.with_stem(file_path.stem + '_repare').with_suffix('.csv')
            df.to_csv(target_csv, index=False, encoding='utf-8')
            print(f"   ✅ Fichier réparé (CSV) créé : {target_csv.name}")
            print(f"   ✅ Vérification OK (écrit {target_csv.stat().st_size} octets)")
            print(f"\n💡 Actions recommandées :")
            print(f"   1. Remplacez examens.xlsx par {target_csv.name} ou chargez directement {target_csv.name} dans l'application")
            print(f"\n   Commandes :")
            print(f"   cd ../data")
            print(f"   mv examens.xlsx examens_old.xlsx")
            print(f"   mv {target_csv.name} examens.csv")
        else:
            # Sauvegarder en Excel propre avec openpyxl (ancienne logique)
            with pd.ExcelWriter(new_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Notes')
            print(f"   ✅ Fichier réparé créé : {new_path.name}")
            # Vérifier que le nouveau fichier fonctionne
            df_verify = pd.read_excel(new_path, engine='openpyxl')
            print(f"   ✅ Vérification OK ({len(df_verify)} lignes)")
            print(f"\n💡 Actions recommandées :")
            print(f"   1. Renommez {new_path.name} en examens.xlsx")
            print(f"   2. Ou modifiez votre code pour utiliser {new_path.name}")
            print(f"\n   Commandes :")
            print(f"   cd ../data")
            print(f"   mv examens.xlsx examens_old.xlsx")
            print(f"   mv {new_path.name} examens.xlsx")
    except Exception as e:
        print(f"   ❌ Erreur lors de la réparation : {e}")
        print(f"\n💡 Solution alternative : renommez le fichier en .csv")
        
else:
    print(f"\n{'=' * 70}")
    print(f"❌ IMPOSSIBLE DE LIRE LE FICHIER")
    print(f"{'=' * 70}")
    print(f"\n💡 Solutions possibles :")
    print(f"   1. Le fichier est vraiment corrompu → réexportez depuis Moodle")
    print(f"   2. Vérifiez que vous avez installé : pip install openpyxl xlrd")
    print(f"   3. Ouvrez le fichier dans Excel et sauvegardez-le à nouveau")
    print(f"   4. Exportez vos données en CSV depuis Excel/Moodle")

print(f"\n{'=' * 70}")
print(f"✅ DIAGNOSTIC TERMINÉ")
print(f"{'=' * 70}\n")