"""
Script de diagnostic rapide pour les fichiers CSV
Identifie le séparateur et les problèmes potentiels
"""
import sys
from pathlib import Path
import csv

def diagnose_csv(file_path):
    """Diagnostique un fichier CSV"""
    print(f"\n{'='*60}")
    print(f"DIAGNOSTIC: {Path(file_path).name}")
    print(f"{'='*60}\n")
    
    # Vérifier l'existence
    if not Path(file_path).exists():
        print(f"❌ ERREUR: Fichier introuvable")
        return
    
    # Vérifier la taille
    size = Path(file_path).stat().st_size
    print(f"📊 Taille: {size} octets ({size/1024:.2f} Ko)")
    
    if size == 0:
        print(f"❌ ERREUR: Fichier vide")
        return
    
    print(f"✅ Fichier non vide\n")
    
    # Lire les premières lignes
    print("🔍 ANALYSE DU CONTENU:")
    print("-" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [f.readline() for _ in range(5)]
    except Exception as e:
        print(f"❌ Erreur de lecture: {e}")
        return
    
    if not lines or all(not line.strip() for line in lines):
        print("❌ ERREUR: Fichier vide ou illisible")
        return
    
    # Afficher les premières lignes
    print("📄 Premières lignes du fichier:")
    for i, line in enumerate(lines[:3], 1):
        print(f"  Ligne {i}: {line.strip()[:80]}")
    print()
    
    # Détecter le séparateur
    print("🔍 DÉTECTION DU SÉPARATEUR:")
    print("-" * 60)
    
    header = lines[0].strip()
    
    separators = {
        ',': header.count(','),
        ';': header.count(';'),
        '\t': header.count('\t'),
        '|': header.count('|')
    }
    
    print("Comptage des séparateurs potentiels:")
    for sep, count in separators.items():
        sep_name = {',': 'Virgule', ';': 'Point-virgule', '\t': 'Tabulation', '|': 'Pipe'}[sep]
        print(f"  {sep_name} ({repr(sep)}): {count}")
    
    best_sep = max(separators.items(), key=lambda x: x[1])
    
    if best_sep[1] == 0:
        print(f"\n❌ PROBLÈME: Aucun séparateur détecté!")
        print("💡 Le fichier semble ne pas être un CSV valide.")
        print("💡 Solution: Ouvrez avec Excel et enregistrez en 'CSV UTF-8'")
        return
    
    sep_char = best_sep[0]
    sep_name = {',': 'Virgule', ';': 'Point-virgule', '\t': 'Tabulation', '|': 'Pipe'}[sep_char]
    print(f"\n✅ Séparateur détecté: {sep_name} ({repr(sep_char)})")
    
    # Compter les colonnes
    print(f"\n📊 STRUCTURE:")
    print("-" * 60)
    
    columns = header.split(sep_char)
    print(f"Nombre de colonnes détectées: {len(columns)}")
    
    if len(columns) == 1:
        print(f"\n❌ PROBLÈME: Une seule colonne détectée!")
        print(f"💡 L'en-tête est: '{header[:50]}...'")
        print(f"💡 Le séparateur détecté ({repr(sep_char)}) ne semble pas correct.")
        print(f"\n💡 SOLUTIONS:")
        print(f"   1. Ouvrez le fichier avec Excel")
        print(f"   2. Vérifiez que les données sont dans plusieurs colonnes")
        print(f"   3. Enregistrez en 'CSV UTF-8 (délimité par des virgules)'")
        print(f"   4. Réessayez l'import")
        return
    
    print(f"✅ {len(columns)} colonnes trouvées\n")
    
    print("📋 Noms des colonnes:")
    for i, col in enumerate(columns[:10], 1):
        print(f"  {i}. {col.strip()}")
    if len(columns) > 10:
        print(f"  ... et {len(columns) - 10} autres colonnes")
    
    # Vérifier les colonnes importantes
    print(f"\n🔍 VÉRIFICATION DES COLONNES REQUISES:")
    print("-" * 60)
    
    columns_lower = [c.lower().strip() for c in columns]
    
    # Chercher une colonne "nom" ou "étudiant"
    name_keywords = ['nom', 'name', 'etudiant', 'student', 'prenom', 'firstname']
    name_cols = [c for c in columns_lower if any(k in c for k in name_keywords)]
    
    if name_cols:
        print(f"✅ Colonne(s) pour les noms trouvée(s): {name_cols}")
    else:
        print(f"⚠️ ATTENTION: Aucune colonne 'nom' ou 'étudiant' détectée")
        print(f"   Colonnes disponibles: {columns_lower[:5]}")
    
    # Chercher une colonne "note"
    note_keywords = ['note', 'score', 'grade', 'mark', '/20', 'total']
    note_cols = [c for c in columns_lower if any(k in c for k in note_keywords)]
    
    if note_cols:
        print(f"✅ Colonne(s) pour les notes trouvée(s): {note_cols}")
    else:
        print(f"⚠️ ATTENTION: Aucune colonne 'note' détectée")
        print(f"   Colonnes disponibles: {columns_lower[:5]}")
    
    # Vérifier les données
    print(f"\n📊 ÉCHANTILLON DES DONNÉES:")
    print("-" * 60)
    
    if len(lines) > 1:
        for i, line in enumerate(lines[1:4], 1):
            values = line.strip().split(sep_char)
            print(f"Ligne {i}: {len(values)} valeurs")
            if len(values) != len(columns):
                print(f"  ⚠️ Nombre de valeurs différent du nombre de colonnes!")
    
    # Résumé
    print(f"\n{'='*60}")
    print("RÉSUMÉ")
    print(f"{'='*60}\n")
    
    if len(columns) > 1 and name_cols and note_cols:
        print("✅ FICHIER VALIDE")
        print("Le fichier semble correct et devrait s'importer sans problème.")
    elif len(columns) == 1:
        print("❌ FICHIER INVALIDE - Une seule colonne")
        print("\n💡 ACTION REQUISE:")
        print("   1. Ouvrez le fichier avec Microsoft Excel")
        print("   2. Fichier > Enregistrer sous")
        print("   3. Format: 'CSV UTF-8 (délimité par des virgules)'")
        print("   4. Réessayez l'import dans le dashboard")
    elif not name_cols or not note_cols:
        print("⚠️ FICHIER INCOMPLET")
        print("\n💡 ACTION REQUISE:")
        print("   Assurez-vous d'avoir au minimum:")
        print("   - Une colonne 'Nom' ou 'Étudiant'")
        print("   - Une colonne 'Note' avec des valeurs numériques (0-20)")
    
    print(f"\n{'='*60}\n")


def main():
    """Point d'entrée"""
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # Chercher les fichiers dans data/
        data_folder = Path("data")
        if not data_folder.exists():
            print("❌ Dossier data/ non trouvé")
            print("💡 Usage: python diagnose_csv.py chemin/vers/fichier.csv")
            return
        
        files = list(data_folder.glob("*.csv"))
        if not files:
            print("❌ Aucun fichier CSV trouvé dans data/")
            return
        
        print("\n📁 Fichiers CSV trouvés dans data/:")
        for i, f in enumerate(files, 1):
            print(f"  {i}. {f.name}")
        
        choice = input("\nChoisissez un numéro (ou Entrée pour le premier): ").strip()
        
        if choice and choice.isdigit() and 1 <= int(choice) <= len(files):
            file_path = files[int(choice) - 1]
        else:
            file_path = files[0]
    
    diagnose_csv(file_path)


if __name__ == "__main__":
    main()
