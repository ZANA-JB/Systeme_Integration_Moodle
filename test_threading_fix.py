"""
Script de test pour vérifier que le problème de threading SQLite est résolu
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import ResultsDatabase
import threading
import time

def test_database_access(db_path, thread_id):
    """Test d'accès à la base de données depuis un thread"""
    try:
        db = ResultsDatabase(db_path)
        print(f"Thread {thread_id}: Connexion réussie")
        
        # Test de lecture
        results = db.get_all_results()
        print(f"Thread {thread_id}: Lecture réussie - {len(results)} résultats")
        
        # Test d'indicateurs
        indicators = db.get_latest_indicators()
        if indicators:
            print(f"Thread {thread_id}: Indicateurs récupérés - {indicators['nombre_etudiants']} étudiants")
        else:
            print(f"Thread {thread_id}: Aucun indicateur trouvé")
        
        # Test de statistiques
        stats = db.get_subject_statistics()
        print(f"Thread {thread_id}: Stats récupérées - {len(stats)} matières")
        
        print(f"✅ Thread {thread_id}: Tous les tests réussis!")
        return True
        
    except Exception as e:
        print(f"❌ Thread {thread_id}: Erreur - {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Test principal"""
    db_path = "data/resultats.db"
    
    print("=" * 60)
    print("TEST DE THREADING SQLITE")
    print("=" * 60)
    
    # Vérifier que la base existe
    if not Path(db_path).exists():
        print(f"❌ Base de données non trouvée: {db_path}")
        print("💡 Veuillez d'abord initialiser la base en mode production")
        return
    
    print(f"\n📊 Test d'accès depuis plusieurs threads...")
    print(f"   Base de données: {db_path}\n")
    
    # Créer plusieurs threads qui accèdent à la base
    threads = []
    results = []
    
    for i in range(5):
        thread = threading.Thread(
            target=lambda tid=i: results.append(test_database_access(db_path, tid))
        )
        threads.append(thread)
        thread.start()
        time.sleep(0.1)  # Petit délai entre les threads
    
    # Attendre que tous les threads se terminent
    for thread in threads:
        thread.join()
    
    print("\n" + "=" * 60)
    if all(results):
        print("✅ TOUS LES TESTS RÉUSSIS!")
        print("✅ Le problème de threading SQLite est résolu!")
    else:
        print("❌ CERTAINS TESTS ONT ÉCHOUÉ")
        print("⚠️ Le problème de threading persiste")
    print("=" * 60)

if __name__ == "__main__":
    main()
