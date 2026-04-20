"""
Script de test et réparation de la base de données
Crée des données de test si la base est vide
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import ResultsDatabase
import pandas as pd

def verifier_et_reparer_base():
    """Vérifie la base de données et crée des données de test si vide"""
    
    print("=" * 60)
    print("DIAGNOSTIC DE LA BASE DE DONNÉES")
    print("=" * 60)
    
    db = ResultsDatabase()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Vérifier les tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"\n✓ Tables trouvées: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Compter les enregistrements
    print("\n📊 Nombre d'enregistrements par table:")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM etudiants")
        nb_etudiants = cursor.fetchone()[0]
        print(f"  - etudiants: {nb_etudiants}")
    except:
        nb_etudiants = 0
        print(f"  - etudiants: 0 (table n'existe pas ou erreur)")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM unites_enseignement")
        nb_ues = cursor.fetchone()[0]
        print(f"  - unites_enseignement: {nb_ues}")
    except:
        nb_ues = 0
        print(f"  - unites_enseignement: 0 (table n'existe pas ou erreur)")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM notes_ue")
        nb_notes = cursor.fetchone()[0]
        print(f"  - notes_ue: {nb_notes}")
    except:
        nb_notes = 0
        print(f"  - notes_ue: 0 (table n'existe pas ou erreur)")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
        nb_bulletins = cursor.fetchone()[0]
        print(f"  - bulletins_consolides: {nb_bulletins}")
    except:
        nb_bulletins = 0
        print(f"  - bulletins_consolides: 0 (table n'existe pas ou erreur)")
    
    conn.close()
    
    # Si aucune donnée, créer des données de test
    if nb_notes == 0:
        print("\n" + "=" * 60)
        print("CRÉATION DE DONNÉES DE TEST")
        print("=" * 60)
        
        # Créer des données de test
        test_data = {
            'etudiant': [
                'Alice DUPONT', 'Bob MARTIN', 'Claire BERNARD', 
                'David PETIT', 'Emma DURAND', 'François LAURENT',
                'Gabrielle SIMON', 'Hugo MICHEL', 'Isabelle LEFEBVRE',
                'Jacques MOREAU'
            ],
            'matiere': ['Mathématiques'] * 10,
            'note': [15.5, 12.0, 17.5, 8.5, 14.0, 16.0, 11.5, 13.0, 18.5, 9.0],
            'coefficient': [2.0] * 10
        }
        
        df1 = pd.DataFrame(test_data)
        
        # Ajouter d'autres matières
        test_data2 = {
            'etudiant': test_data['etudiant'],
            'matiere': ['Physique'] * 10,
            'note': [14.0, 11.5, 16.0, 10.0, 13.5, 15.0, 12.0, 14.5, 17.0, 8.5],
            'coefficient': [2.0] * 10
        }
        df2 = pd.DataFrame(test_data2)
        
        test_data3 = {
            'etudiant': test_data['etudiant'],
            'matiere': ['Informatique'] * 10,
            'note': [16.0, 13.0, 18.0, 9.0, 15.0, 17.0, 12.5, 14.0, 19.0, 10.0],
            'coefficient': [3.0] * 10
        }
        df3 = pd.DataFrame(test_data3)
        
        # Combiner tous les DataFrames
        df_all = pd.concat([df1, df2, df3], ignore_index=True)
        
        print(f"\n📝 Création de {len(df_all)} notes de test...")
        
        # Insérer dans la base
        success = db.consolidate_notes(df_all, user_id=1, source='test')
        
        if success:
            print("✅ Données de test créées avec succès!")
            
            # Générer les bulletins
            print("\n📋 Génération des bulletins...")
            bulletin_stats = db.generer_bulletins_consolides()
            print(f"✅ {bulletin_stats.get('bulletins_generes', 0)} bulletins générés")
            
            # Calculer les indicateurs
            print("\n📊 Calcul des indicateurs de performance...")
            indicators = db.calculer_indicateurs_performance()
            if indicators:
                print(f"✅ Indicateurs calculés:")
                print(f"  - Moyenne classe: {indicators.get('moyenne_classe', 0):.2f}/20")
                print(f"  - Taux réussite: {indicators.get('taux_reussite', 0):.1f}%")
                print(f"  - Taux excellence: {indicators.get('taux_excellence', 0):.1f}%")
        else:
            print("❌ Erreur lors de la création des données de test")
    
    else:
        print("\n✓ La base contient déjà des données")
        
        # Vérifier si les bulletins existent
        if nb_bulletins == 0 and nb_notes > 0:
            print("\n⚠️ Notes présentes mais pas de bulletins")
            print("📋 Génération des bulletins...")
            bulletin_stats = db.generer_bulletins_consolides()
            print(f"✅ {bulletin_stats.get('bulletins_generes', 0)} bulletins générés")
            
            print("\n📊 Calcul des indicateurs...")
            indicators = db.calculer_indicateurs_performance()
            if indicators:
                print(f"✅ Indicateurs calculés")
    
    print("\n" + "=" * 60)
    print("VÉRIFICATION FINALE")
    print("=" * 60)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM notes_ue")
    print(f"✓ Notes en base: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
    print(f"✓ Bulletins en base: {cursor.fetchone()[0]}")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM indicateurs_performance")
        print(f"✓ Indicateurs en base: {cursor.fetchone()[0]}")
    except:
        print(f"✓ Indicateurs en base: 0")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ DIAGNOSTIC TERMINÉ")
    print("=" * 60)
    print("\nVous pouvez maintenant lancer: DEMARRAGE.bat")

if __name__ == "__main__":
    verifier_et_reparer_base()
