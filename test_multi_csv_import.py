"""
Script de test pour le système d'import multi-CSV
"""
import sys
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from csv_import_manager import CSVImportManager
from database import ResultsDatabase
import pandas as pd

def create_test_csv_files():
    """Crée des fichiers CSV de test au format Moodle"""
    data_folder = Path("data")
    data_folder.mkdir(exist_ok=True)
    
    # Fichier 1 : UE1 - Mathématiques
    df1 = pd.DataFrame({
        'Prénom/Nom': ['Jean DUPONT', 'Marie MARTIN', 'Pierre DURAND'],
        'État': ['Terminé', 'Terminé', 'Terminé'],
        'Commencé le': ['01/06/2025 10:00', '01/06/2025 10:05', '01/06/2025 10:10'],
        'Terminé': ['01/06/2025 11:30', '01/06/2025 11:25', '01/06/2025 11:35'],
        'Note/20,00': [15.5, 12.0, 14.5]
    })
    file1 = data_folder / 'Examen_UE1_Mathematiques_Juin2025_notes.csv'
    df1.to_csv(file1, index=False, encoding='utf-8')
    print(f"✓ Créé: {file1.name}")
    
    # Fichier 2 : UE2 - Informatique
    df2 = pd.DataFrame({
        'Prénom/Nom': ['Jean DUPONT', 'Marie MARTIN', 'Pierre DURAND'],
        'État': ['Terminé', 'Terminé', 'Terminé'],
        'Commencé le': ['02/06/2025 14:00', '02/06/2025 14:05', '02/06/2025 14:10'],
        'Terminé': ['02/06/2025 16:00', '02/06/2025 15:55', '02/06/2025 16:05'],
        'Note/20,00': [16.0, 14.5, 13.0]
    })
    file2 = data_folder / 'Examen_UE2_Informatique_Juin2025_notes.csv'
    df2.to_csv(file2, index=False, encoding='utf-8')
    print(f"✓ Créé: {file2.name}")
    
    # Fichier 3 : UE3 - Gestion d'Entreprise
    df3 = pd.DataFrame({
        'Prénom/Nom': ['Jean DUPONT', 'Marie MARTIN', 'Pierre DURAND'],
        'État': ['Terminé', 'Terminé', 'Terminé'],
        'Commencé le': ['03/06/2025 09:00', '03/06/2025 09:05', '03/06/2025 09:10'],
        'Terminé': ['03/06/2025 11:00', '03/06/2025 10:55', '03/06/2025 11:05'],
        'Note/20,00': [14.0, 16.5, 15.5]
    })
    file3 = data_folder / 'Examen_UE3_GestionEntreprise_Juin2025_notes.csv'
    df3.to_csv(file3, index=False, encoding='utf-8')
    print(f"✓ Créé: {file3.name}")
    
    return [str(file1), str(file2), str(file3)]

def test_metadata_extraction():
    """Test de l'extraction des métadonnées"""
    print("\n" + "="*60)
    print("TEST 1 : Extraction des métadonnées du nom de fichier")
    print("="*60)
    
    db = ResultsDatabase("data/test_resultats.db")
    importer = CSVImportManager(db)
    
    test_files = [
        "Examen_UE1_Mathematiques_Juin2025_notes.csv",
        "TP_UE2_Informatique_Janvier2025_notes.csv",
        "Projet_UE3_GestionEntreprise_Decembre2024_notes.csv"
    ]
    
    for filename in test_files:
        metadata = importer.extract_metadata_from_filename(filename)
        print(f"\n📁 Fichier: {filename}")
        print(f"   Type évaluation: {metadata['type_evaluation']}")
        print(f"   Code UE: {metadata['code_ue']}")
        print(f"   Nom UE: {metadata['nom_ue']}")
        print(f"   Session: {metadata['session']}")
        print(f"   Année: {metadata.get('annee', 'N/A')}")

def test_multi_import():
    """Test de l'import multi-fichiers"""
    print("\n" + "="*60)
    print("TEST 2 : Import multi-fichiers CSV")
    print("="*60)
    
    # Créer les fichiers de test
    print("\n📝 Création des fichiers de test...")
    files = create_test_csv_files()
    
    # Initialiser la base de données
    db = ResultsDatabase("data/test_resultats.db")
    importer = CSVImportManager(db)
    
    # Import multiple
    print("\n🚀 Lancement de l'import multi-fichiers...")
    stats = importer.import_multiple_csv(
        file_paths=files,
        cohorte_id=None,
        importe_par=1  # ID admin fictif
    )
    
    # Afficher les résultats
    print("\n" + "="*60)
    print("RÉSULTATS DE L'IMPORT")
    print("="*60)
    print(f"📁 Fichiers traités: {stats['total_files']}")
    print(f"✓ Réussis: {stats['success']}")
    print(f"✗ Échoués: {stats['failed']}")
    print(f"📝 Notes importées: {stats['total_notes']}")
    print(f"📚 UEs: {', '.join(stats['ues_imported'])}")

def test_bulletin_generation():
    """Test de la génération de bulletin consolidé"""
    print("\n" + "="*60)
    print("TEST 3 : Génération de bulletin consolidé")
    print("="*60)
    
    db = ResultsDatabase("data/test_resultats.db")
    importer = CSVImportManager(db)
    
    # Récupérer le bulletin du premier étudiant
    bulletin = importer.get_bulletin_etudiant(etudiant_id=1)
    
    if bulletin:
        print(f"\n👤 Étudiant: {bulletin['etudiant']['prenom']} {bulletin['etudiant']['nom']}")
        print(f"\n📚 Notes par UE:")
        for note in bulletin['notes']:
            print(f"   {note['code_ue']} - {note['nom_ue']}: {note['note']}/20")
        
        if bulletin['synthese']:
            print(f"\n📊 Synthèse:")
            print(f"   Moyenne générale: {bulletin['synthese']['moyenne']:.2f}/20")
            print(f"   Mention: {bulletin['synthese']['mention']}")
            print(f"   Statut: {bulletin['synthese']['statut']}")
            print(f"   Nombre d'UE: {bulletin['synthese']['nb_ues']}")
    else:
        print("❌ Aucun bulletin trouvé")

def main():
    """Fonction principale de test"""
    print("\n" + "="*70)
    print("   TESTS DU SYSTÈME D'IMPORT MULTI-CSV MOODLE 2iE")
    print("="*70)
    
    try:
        # Test 1 : Extraction métadonnées
        test_metadata_extraction()
        
        # Test 2 : Import multi-fichiers
        test_multi_import()
        
        # Test 3 : Génération bulletin
        test_bulletin_generation()
        
        print("\n" + "="*70)
        print("✅ TOUS LES TESTS SONT TERMINÉS")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
