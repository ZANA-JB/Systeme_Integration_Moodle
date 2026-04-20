"""
Script de diagnostic pour le mode production
Vérifie l'état de la base de données et les données disponibles
"""
import sys
from pathlib import Path
import sqlite3

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent))

from database import ResultsDatabase


def check_database_exists():
    """Vérifie si la base de données existe"""
    db_path = Path(__file__).parent.parent / "data" / "resultats.db"
    return db_path.exists(), db_path


def diagnose():
    """Diagnostic complet de la base de données"""
    print("=" * 70)
    print("   DIAGNOSTIC DE LA BASE DE DONNÉES PRODUCTION")
    print("=" * 70)
    print()
    
    # Vérifier l'existence
    exists, db_path = check_database_exists()
    print(f"📁 Base de données: {db_path}")
    print(f"   {'✓' if exists else '✗'} Fichier {'existe' if exists else 'N\'EXISTE PAS'}")
    
    if not exists:
        print("\n❌ La base de données n'existe pas!")
        print("\n💡 Pour créer la base de données:")
        print("   1. Exécutez: INIT_PRODUCTION.bat")
        print("   2. Ou exécutez: python src\\init_production_data.py")
        return False
    
    print()
    
    # Connexion à la base
    try:
        db = ResultsDatabase(str(db_path))
        print("✓ Connexion à la base de données réussie")
    except Exception as e:
        print(f"❌ Erreur de connexion: {str(e)}")
        return False
    
    print()
    print("=" * 70)
    print("   CONTENU DE LA BASE DE DONNÉES")
    print("=" * 70)
    print()
    
    # Vérifier les utilisateurs
    print("👥 UTILISATEURS")
    print("-" * 70)
    try:
        cursor = db.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM utilisateurs")
        nb_users = cursor.fetchone()[0]
        print(f"   Total: {nb_users} utilisateur(s)")
        
        if nb_users > 0:
            print("\n   Liste des utilisateurs:")
            cursor.execute("""
                SELECT username, nom, prenom, email, role, actif 
                FROM utilisateurs 
                ORDER BY role, nom
            """)
            for row in cursor.fetchall():
                actif = "✓" if row[5] else "✗"
                print(f"   {actif} {row[0]:15} | {row[1]:15} {row[2] or '':15} | {row[3]:25} | {row[4]:12}")
        else:
            print("   ⚠️ Aucun utilisateur trouvé!")
            print("   💡 Exécutez INIT_PRODUCTION.bat pour créer les utilisateurs par défaut")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("🎓 ÉTUDIANTS")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM etudiants")
        nb_students = cursor.fetchone()[0]
        print(f"   Total: {nb_students} étudiant(s)")
        
        if nb_students > 0:
            cursor.execute("SELECT nom FROM etudiants ORDER BY nom LIMIT 10")
            print("\n   Premiers étudiants:")
            for i, row in enumerate(cursor.fetchall(), 1):
                print(f"   {i}. {row[0]}")
            if nb_students > 10:
                print(f"   ... et {nb_students - 10} autre(s)")
        else:
            print("   ⚠️ Aucun étudiant trouvé!")
            print("   💡 Importez des données avec INIT_PRODUCTION.bat")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("📚 MATIÈRES")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM matieres")
        nb_subjects = cursor.fetchone()[0]
        print(f"   Total: {nb_subjects} matière(s)")
        
        if nb_subjects > 0:
            cursor.execute("SELECT nom, coefficient FROM matieres ORDER BY nom")
            print("\n   Liste des matières:")
            for row in cursor.fetchall():
                print(f"   - {row[0]:30} (coef: {row[1]})")
        else:
            print("   ⚠️ Aucune matière trouvée!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("📊 NOTES")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM notes")
        nb_notes = cursor.fetchone()[0]
        print(f"   Total: {nb_notes} note(s)")
        
        if nb_notes > 0:
            cursor.execute("SELECT AVG(note), MIN(note), MAX(note) FROM notes")
            avg, min_n, max_n = cursor.fetchone()
            print(f"   Moyenne: {avg:.2f}/20")
            print(f"   Min: {min_n:.2f}/20")
            print(f"   Max: {max_n:.2f}/20")
        else:
            print("   ⚠️ Aucune note trouvée!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("🎯 RÉSULTATS")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM resultats")
        nb_results = cursor.fetchone()[0]
        print(f"   Total: {nb_results} résultat(s) calculé(s)")
        
        if nb_results > 0:
            cursor.execute("""
                SELECT AVG(moyenne_generale), MIN(moyenne_generale), MAX(moyenne_generale) 
                FROM resultats
            """)
            avg, min_r, max_r = cursor.fetchone()
            print(f"   Moyenne générale: {avg:.2f}/20")
            print(f"   Min: {min_r:.2f}/20")
            print(f"   Max: {max_r:.2f}/20")
            
            cursor.execute("SELECT mention, COUNT(*) FROM resultats GROUP BY mention")
            print("\n   Répartition des mentions:")
            for row in cursor.fetchall():
                print(f"   - {row[0]:20}: {row[1]} étudiant(s)")
        else:
            print("   ⚠️ Aucun résultat calculé!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("📈 INDICATEURS")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM indicateurs")
        nb_indicators = cursor.fetchone()[0]
        print(f"   Total: {nb_indicators} calcul(s) d'indicateurs")
        
        if nb_indicators > 0:
            cursor.execute("""
                SELECT nombre_etudiants, moyenne_classe, taux_reussite, 
                       taux_excellence, date_calcul
                FROM indicateurs
                ORDER BY date_calcul DESC
                LIMIT 1
            """)
            row = cursor.fetchone()
            print(f"\n   Derniers indicateurs calculés:")
            print(f"   - Nombre d'étudiants: {row[0]}")
            print(f"   - Moyenne classe: {row[1]:.2f}/20")
            print(f"   - Taux réussite: {row[2]:.1f}%")
            print(f"   - Taux excellence: {row[3]:.1f}%")
            print(f"   - Date calcul: {row[4]}")
        else:
            print("   ⚠️ Aucun indicateur calculé!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("📝 HISTORIQUE DES IMPORTS")
    print("-" * 70)
    try:
        cursor.execute("SELECT COUNT(*) FROM imports")
        nb_imports = cursor.fetchone()[0]
        print(f"   Total: {nb_imports} import(s)")
        
        if nb_imports > 0:
            cursor.execute("""
                SELECT fichier_source, nombre_lignes, statut, date_import
                FROM imports
                ORDER BY date_import DESC
                LIMIT 5
            """)
            print("\n   Derniers imports:")
            for row in cursor.fetchall():
                status = "✓" if row[2] == "SUCCESS" else "✗"
                print(f"   {status} {row[0]:40} | {row[1]:5} lignes | {row[3]}")
        else:
            print("   ⚠️ Aucun import enregistré!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    print()
    print("=" * 70)
    
    # Vérification finale
    all_ok = True
    warnings = []
    
    if nb_users == 0:
        all_ok = False
        warnings.append("Aucun utilisateur")
    if nb_students == 0:
        all_ok = False
        warnings.append("Aucun étudiant")
    if nb_notes == 0:
        all_ok = False
        warnings.append("Aucune note")
    if nb_results == 0:
        all_ok = False
        warnings.append("Aucun résultat")
    
    if all_ok:
        print("✅ La base de données est complète et prête à l'utilisation!")
    else:
        print("⚠️ ATTENTION: La base de données est incomplète!")
        print(f"\n   Problèmes détectés:")
        for w in warnings:
            print(f"   - {w}")
        print("\n💡 Solution:")
        print("   1. Assurez-vous qu'un fichier de données est présent dans data/")
        print("   2. Exécutez: INIT_PRODUCTION.bat")
        print("   3. Ou exécutez: python src\\init_production_data.py")
    
    print("=" * 70)
    print()
    
    db.close()
    return all_ok


if __name__ == "__main__":
    success = diagnose()
    sys.exit(0 if success else 1)
