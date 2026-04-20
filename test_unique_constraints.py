"""
Test des corrections de contraintes uniques pour étudiants et UE
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import ResultsDatabase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_insert_student_duplicates():
    """Test insertion d'étudiants avec noms identiques"""
    print("\n" + "="*60)
    print("TEST 1: Insertion d'étudiants avec contraintes uniques")
    print("="*60)
    
    db = ResultsDatabase("data/test_constraints.db")
    
    # Test 1: Insertion normale
    print("\n1️⃣ Insertion d'un nouvel étudiant...")
    id1 = db.insert_student("DUPONT", "Jean")
    print(f"   ✓ Étudiant créé avec ID: {id1}")
    
    # Test 2: Réinsertion du même étudiant (devrait retourner le même ID)
    print("\n2️⃣ Réinsertion du même étudiant...")
    id2 = db.insert_student("DUPONT", "Jean")
    print(f"   ✓ ID retourné: {id2}")
    assert id1 == id2, f"❌ ERREUR: IDs différents ({id1} vs {id2})"
    print("   ✅ SUCCÈS: Même ID retourné, pas de doublon")
    
    # Test 3: Insertion étudiant avec prénom différent mais même nom
    print("\n3️⃣ Insertion d'un homonyme (même nom, prénom différent)...")
    id3 = db.insert_student("DUPONT", "Marie")
    print(f"   ✓ Nouvel étudiant créé avec ID: {id3}")
    assert id3 != id1, f"❌ ERREUR: Même ID pour deux personnes différentes"
    print("   ✅ SUCCÈS: ID différent pour l'homonyme")
    
    # Test 4: Insertion sans prénom puis avec prénom
    print("\n4️⃣ Insertion sans prénom puis mise à jour avec prénom...")
    id4 = db.insert_student("MARTIN")
    print(f"   ✓ Étudiant créé sans prénom, ID: {id4}")
    id5 = db.insert_student("MARTIN", "Paul")
    print(f"   ✓ Mise à jour avec prénom, ID: {id5}")
    assert id4 == id5, f"❌ ERREUR: IDs différents lors de la mise à jour"
    print("   ✅ SUCCÈS: Mise à jour du prénom sans créer de doublon")
    
    db.close()
    print("\n✅ TOUS LES TESTS ÉTUDIANTS PASSÉS !")

def test_insert_ue_duplicates():
    """Test insertion d'UE avec contraintes uniques"""
    print("\n" + "="*60)
    print("TEST 2: Insertion d'UE avec contraintes uniques")
    print("="*60)
    
    db = ResultsDatabase("data/test_constraints.db")
    
    # Test 1: Insertion normale
    print("\n1️⃣ Insertion d'une nouvelle UE...")
    ue_id1 = db.insert_subject("Mathématiques", coefficient=3.0, session="Session 1")
    print(f"   ✓ UE créée avec ID: {ue_id1}")
    
    # Test 2: Réinsertion de la même UE (même code + session)
    print("\n2️⃣ Réinsertion de la même UE...")
    ue_id2 = db.insert_subject("Mathématiques", coefficient=3.0, session="Session 1")
    print(f"   ✓ ID retourné: {ue_id2}")
    assert ue_id1 == ue_id2, f"❌ ERREUR: IDs différents ({ue_id1} vs {ue_id2})"
    print("   ✅ SUCCÈS: Même ID retourné, pas de doublon")
    
    # Test 3: Insertion UE avec session différente
    print("\n3️⃣ Insertion de la même matière mais session différente...")
    ue_id3 = db.insert_subject("Mathématiques", coefficient=3.0, session="Session 2")
    print(f"   ✓ Nouvelle UE créée avec ID: {ue_id3}")
    assert ue_id3 != ue_id1, f"❌ ERREUR: Même ID pour deux sessions différentes"
    print("   ✅ SUCCÈS: ID différent pour session différente")
    
    # Test 4: Insertion avec enseignant
    print("\n4️⃣ Insertion UE avec enseignant...")
    ue_id4 = db.insert_subject("Physique", coefficient=2.0, enseignant_id=1, session="Session 1")
    print(f"   ✓ UE créée avec enseignant, ID: {ue_id4}")
    
    # Test 5: Réinsertion avec enseignant différent (devrait mettre à jour)
    print("\n5️⃣ Réinsertion avec enseignant différent...")
    ue_id5 = db.insert_subject("Physique", coefficient=2.0, enseignant_id=2, session="Session 1")
    print(f"   ✓ ID retourné: {ue_id5}")
    assert ue_id4 == ue_id5, f"❌ ERREUR: IDs différents lors de la mise à jour"
    print("   ✅ SUCCÈS: Enseignant mis à jour sans créer de doublon")
    
    db.close()
    print("\n✅ TOUS LES TESTS UE PASSÉS !")

def test_csv_import_duplicates():
    """Test import CSV avec gestion des doublons"""
    print("\n" + "="*60)
    print("TEST 3: Import CSV avec gestion des doublons")
    print("="*60)
    
    db = ResultsDatabase("data/test_constraints.db")
    
    import pandas as pd
    
    # Créer un DataFrame de test avec doublons
    df_test = pd.DataFrame({
        'etudiant': ['Jean DUPONT', 'Jean DUPONT', 'Marie DUPONT', 'Jean DUPONT'],
        'matiere': ['Maths', 'Physique', 'Maths', 'Chimie'],
        'note': [15.5, 14.0, 16.0, 13.5],
        'coefficient': [3.0, 2.0, 3.0, 2.0]
    })
    
    print(f"\n📊 DataFrame de test: {len(df_test)} lignes")
    print("   - 3x Jean DUPONT (même étudiant)")
    print("   - 1x Marie DUPONT (homonyme)")
    
    # Importer les notes
    print("\n🔄 Import des notes...")
    success = db.consolidate_notes(df_test, user_id=1, source='csv')
    
    if success:
        print("   ✅ Import réussi")
        
        # Vérifier le nombre d'étudiants
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(DISTINCT nom) FROM etudiants")
        nb_etudiants = cursor.fetchone()[0]
        print(f"\n📊 Étudiants uniques créés: {nb_etudiants}")
        
        # Vérifier le nombre de notes
        cursor.execute("SELECT COUNT(*) FROM notes_ue")
        nb_notes = cursor.fetchone()[0]
        print(f"📝 Notes insérées: {nb_notes}")
        
        # Vérifier le nombre d'UE
        cursor.execute("SELECT COUNT(*) FROM unites_enseignement")
        nb_ues = cursor.fetchone()[0]
        print(f"📚 UE créées: {nb_ues}")
        
        conn.close()
        
        assert nb_etudiants <= 2, f"❌ ERREUR: Trop d'étudiants créés ({nb_etudiants})"
        assert nb_notes == 4, f"❌ ERREUR: Nombre de notes incorrect ({nb_notes})"
        assert nb_ues == 3, f"❌ ERREUR: Nombre d'UE incorrect ({nb_ues})"
        
        print("\n   ✅ Vérifications passées:")
        print(f"      - Maximum 2 étudiants distincts")
        print(f"      - 4 notes insérées")
        print(f"      - 3 UE distinctes")
    else:
        print("   ❌ Import échoué")
        return False
    
    db.close()
    print("\n✅ TEST IMPORT CSV PASSÉ !")
    return True

if __name__ == "__main__":
    try:
        print("\n" + "🧪 " + "="*58)
        print("   TESTS DES CORRECTIONS DE CONTRAINTES UNIQUES")
        print("   " + "="*58)
        
        # Nettoyer la base de test
        import os
        test_db = "data/test_constraints.db"
        if os.path.exists(test_db):
            os.remove(test_db)
            print(f"\n🗑️  Base de test supprimée: {test_db}")
        
        # Exécuter les tests
        test_insert_student_duplicates()
        test_insert_ue_duplicates()
        test_csv_import_duplicates()
        
        print("\n" + "="*60)
        print("🎉 TOUS LES TESTS RÉUSSIS ! 🎉")
        print("="*60)
        print("\n✅ Les corrections fonctionnent correctement:")
        print("   - Gestion des doublons étudiants")
        print("   - Gestion des doublons UE")
        print("   - Import CSV sans erreurs de contraintes")
        print("\n💡 Le dashboard se mettra à jour automatiquement après import")
        
    except Exception as e:
        print(f"\n❌ ERREUR LORS DES TESTS: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
