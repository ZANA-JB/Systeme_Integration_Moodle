"""
Script de test pour valider la structure de la base de données examens
"""
import sys
import os

# Ajouter le dossier src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from examen_manager import ExamenManager
from database import ResultsDatabase
import pandas as pd

def test_structure_base():
    """Test de la structure de la base de données"""
    print("\n" + "="*70)
    print("TEST 1 : Structure de la base de données")
    print("="*70)
    
    try:
        db = ResultsDatabase("data/resultats.db")
        print("✅ Base de données initialisée")
        
        # Vérifier les tables
        import sqlite3
        conn = sqlite3.connect("data/resultats.db")
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"\n📊 Tables trouvées : {len(tables)}")
        for table in sorted(tables):
            print(f"   • {table}")
        
        # Vérifier que les nouvelles tables existent
        tables_requises = ['examens', 'quartiles_examens', 'etudiants']
        for table in tables_requises:
            if table in tables:
                print(f"✅ Table '{table}' présente")
            else:
                print(f"❌ Table '{table}' manquante")
                return False
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        return False


def test_import_csv():
    """Test d'import d'un fichier CSV d'examens"""
    print("\n" + "="*70)
    print("TEST 2 : Import du fichier CSV de test")
    print("="*70)
    
    try:
        manager = ExamenManager("data/resultats.db")
        
        csv_path = "data/examens_test.csv"
        
        if not os.path.exists(csv_path):
            print(f"⚠️  Fichier de test non trouvé : {csv_path}")
            return False
        
        print(f"📥 Import depuis : {csv_path}")
        
        success = manager.importer_examens_depuis_csv(
            csv_path=csv_path,
            matiere_nom="Mathématiques Test",
            user_id=1
        )
        
        if success:
            print("✅ Import réussi")
            return True
        else:
            print("❌ Échec de l'import")
            return False
            
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_recuperation_donnees():
    """Test de récupération des données importées"""
    print("\n" + "="*70)
    print("TEST 3 : Récupération des données")
    print("="*70)
    
    try:
        manager = ExamenManager("data/resultats.db")
        
        # Récupérer les examens
        df = manager.get_examens_par_matiere("Mathématiques Test")
        
        if df.empty:
            print("❌ Aucune donnée récupérée")
            return False
        
        print(f"✅ {len(df)} examens récupérés")
        
        # Afficher les colonnes
        print(f"\n📊 Colonnes disponibles : {len(df.columns)}")
        for col in df.columns:
            print(f"   • {col}")
        
        # Vérifier la présence des quartiles
        q_cols = [c for c in df.columns if c.startswith('Q')]
        print(f"\n✅ {len(q_cols)} quartiles trouvés (Q1 à Q{len(q_cols)})")
        
        # Afficher les 3 premières lignes
        print("\n📋 Aperçu des données (3 premières lignes) :")
        print(df[['Numero', 'Nom', 'Prenom', 'État', 'Note/20']].head(3).to_string())
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_statistiques():
    """Test du calcul des statistiques"""
    print("\n" + "="*70)
    print("TEST 4 : Calcul des statistiques")
    print("="*70)
    
    try:
        manager = ExamenManager("data/resultats.db")
        
        stats = manager.get_statistiques_examens("Mathématiques Test")
        
        if not stats:
            print("❌ Aucune statistique calculée")
            return False
        
        print("✅ Statistiques calculées :")
        print(f"   • Nombre d'étudiants : {stats['nb_etudiants']}")
        print(f"   • Moyenne : {stats['moyenne']}/20")
        print(f"   • Note minimale : {stats['note_min']}/20")
        print(f"   • Note maximale : {stats['note_max']}/20")
        print(f"   • Examens terminés : {stats['nb_termines']}")
        print(f"   • Taux de complétion : {stats['taux_completion']}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        return False


def test_export_excel():
    """Test d'export vers Excel"""
    print("\n" + "="*70)
    print("TEST 5 : Export vers Excel")
    print("="*70)
    
    try:
        manager = ExamenManager("data/resultats.db")
        
        output_path = "output/test_examens.xlsx"
        
        # Créer le dossier output s'il n'existe pas
        os.makedirs("output", exist_ok=True)
        
        success = manager.exporter_examens_vers_excel(
            matiere_nom="Mathématiques Test",
            output_path=output_path
        )
        
        if success and os.path.exists(output_path):
            size = os.path.getsize(output_path)
            print(f"✅ Export Excel réussi")
            print(f"   • Fichier : {output_path}")
            print(f"   • Taille : {size:,} octets")
            return True
        else:
            print("❌ Échec de l'export")
            return False
            
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        return False


def test_analyse_quartiles():
    """Test d'analyse des quartiles"""
    print("\n" + "="*70)
    print("TEST 6 : Analyse des quartiles")
    print("="*70)
    
    try:
        manager = ExamenManager("data/resultats.db")
        
        df = manager.get_examens_par_matiere("Mathématiques Test")
        
        # Identifier les colonnes de quartiles
        q_cols = [c for c in df.columns if c.startswith('Q') and c[1:].isdigit()]
        
        if not q_cols:
            print("⚠️  Aucun quartile trouvé dans les données")
            return True  # Pas une erreur, juste pas de quartiles
        
        print(f"✅ {len(q_cols)} quartiles analysés")
        
        # Questions les plus réussies
        q_means = df[q_cols].mean()
        top_success = q_means.sort_values(ascending=False).head(5)
        
        print("\n🏆 Top 5 questions les plus réussies :")
        for q, score in top_success.items():
            print(f"   • {q} : {score:.2f}")
        
        # Questions les plus difficiles
        top_difficult = q_means.sort_values().head(5)
        
        print("\n⚠️  Top 5 questions les plus difficiles :")
        for q, score in top_difficult.items():
            print(f"   • {q} : {score:.2f}")
        
        # Taux de réussite global
        taux_reussite = (df[q_cols] >= 0.5).sum() / len(df) * 100
        taux_global = taux_reussite.mean()
        
        print(f"\n📊 Taux de réussite global : {taux_global:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        return False


def main():
    """Fonction principale de test"""
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*18 + "TEST COMPLET - EXAMENS AVEC QUARTILES" + " "*13 + "║")
    print("╚" + "="*68 + "╝")
    
    tests = [
        ("Structure base de données", test_structure_base),
        ("Import CSV", test_import_csv),
        ("Récupération données", test_recuperation_donnees),
        ("Calcul statistiques", test_statistiques),
        ("Export Excel", test_export_excel),
        ("Analyse quartiles", test_analyse_quartiles)
    ]
    
    resultats = []
    
    for nom_test, fonction_test in tests:
        try:
            resultat = fonction_test()
            resultats.append((nom_test, resultat))
        except Exception as e:
            print(f"\n❌ Erreur critique dans {nom_test}: {str(e)}")
            resultats.append((nom_test, False))
    
    # Résumé final
    print("\n" + "="*70)
    print("RÉSUMÉ DES TESTS")
    print("="*70)
    
    reussis = sum(1 for _, r in resultats if r)
    total = len(resultats)
    
    for nom_test, resultat in resultats:
        statut = "✅ RÉUSSI" if resultat else "❌ ÉCHOUÉ"
        print(f"{statut:12} : {nom_test}")
    
    print(f"\n{'='*70}")
    print(f"RÉSULTAT GLOBAL : {reussis}/{total} tests réussis ({reussis/total*100:.0f}%)")
    print(f"{'='*70}\n")
    
    if reussis == total:
        print("🎉 TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS ! 🎉")
        print("\n✅ La structure de base de données pour les examens est opérationnelle.")
        print("✅ Vous pouvez maintenant importer vos propres fichiers CSV Moodle.")
        print("\n📚 Consultez GUIDE_IMPORT_EXAMENS_QUARTILES.md pour plus d'informations.\n")
        return 0
    else:
        print("⚠️  Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
