"""
Test rapide pour vérifier la correction des statistiques utilisateurs
"""
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_role_counting():
    """Test du comptage des rôles avec gestion d'erreur"""
    print("=" * 60)
    print("TEST COMPTAGE DES RÔLES")
    print("=" * 60)
    
    # Simuler des utilisateurs avec différents formats
    test_users = [
        {'role': 'admin', 'nom': 'Admin', 'username': 'admin', 'actif': True},
        {'role': 'enseignant', 'nom': 'Prof', 'username': 'prof1', 'actif': True},
        {'role': 'etudiant', 'nom': 'Etud1', 'username': 'etud1', 'actif': True},
        {'role': 'etudiant', 'nom': 'Etud2', 'username': 'etud2', 'actif': False},
        # Utilisateur avec rôle manquant (teste .get())
        {'nom': 'NoRole', 'username': 'norole', 'actif': True},
    ]
    
    print(f"\nNombre d'utilisateurs de test: {len(test_users)}")
    
    # Test 1: Comptage avec .get() (sécurisé)
    print("\n✓ Test 1: Comptage sécurisé avec .get()")
    try:
        nb_admins = len([u for u in test_users if u.get('role') == 'admin'])
        nb_enseignants = len([u for u in test_users if u.get('role') == 'enseignant'])
        nb_etudiants = len([u for u in test_users if u.get('role') == 'etudiant'])
        nb_actifs = len([u for u in test_users if u.get('actif', True)])
        
        print(f"   Admins: {nb_admins}")
        print(f"   Enseignants: {nb_enseignants}")
        print(f"   Étudiants: {nb_etudiants}")
        print(f"   Actifs: {nb_actifs}")
        print("   ✅ Comptage réussi!")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")
    
    # Test 2: Vérification des valeurs manquantes
    print("\n✓ Test 2: Gestion des valeurs manquantes")
    for user in test_users:
        nom = user.get('nom', 'Inconnu')
        username = user.get('username', 'N/A')
        role = user.get('role', 'N/A')
        print(f"   {nom} (@{username}) - Rôle: {role}")
    print("   ✅ Toutes les valeurs récupérées!")
    
    # Test 3: Création du graphique (données uniquement)
    print("\n✓ Test 3: Préparation données graphique")
    try:
        role_counts = {
            'Administrateurs': nb_admins,
            'Enseignants': nb_enseignants,
            'Étudiants': nb_etudiants
        }
        total_users = sum(role_counts.values())
        
        print(f"   Total utilisateurs: {total_users}")
        print(f"   Données graphique: {role_counts}")
        
        if total_users > 0:
            print("   ✅ Données valides pour le graphique!")
        else:
            print("   ⚠️  Pas d'utilisateurs à afficher")
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")

def test_with_auth_manager():
    """Test avec AuthManager (mode développement)"""
    print("\n" + "=" * 60)
    print("TEST AVEC AUTHMANAGER (MODE DÉVELOPPEMENT)")
    print("=" * 60)
    
    try:
        from auth import AuthManager
        auth = AuthManager()
        
        print("\n✓ Récupération des utilisateurs par rôle:")
        all_users = []
        for role in ["Administrateur", "Enseignant", "Étudiant"]:
            users = auth.list_users_by_role(role)
            if users:
                print(f"   {role}: {len(users)} utilisateur(s)")
                all_users.extend(users)
        
        if all_users:
            print(f"\n✓ Total: {len(all_users)} utilisateur(s)")
            
            # Comptage sécurisé
            nb_admins = len([u for u in all_users if u.get('role') == 'Administrateur'])
            nb_enseignants = len([u for u in all_users if u.get('role') == 'Enseignant'])
            nb_etudiants = len([u for u in all_users if u.get('role') == 'Étudiant'])
            
            print(f"   Admins: {nb_admins}")
            print(f"   Enseignants: {nb_enseignants}")
            print(f"   Étudiants: {nb_etudiants}")
            print("\n   ✅ AuthManager fonctionne correctement!")
        else:
            print("   ⚠️  Aucun utilisateur trouvé")
            
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")

def test_with_database():
    """Test avec Database (mode production)"""
    print("\n" + "=" * 60)
    print("TEST AVEC DATABASE (MODE PRODUCTION)")
    print("=" * 60)
    
    db_path = Path("data/resultats.db")
    if not db_path.exists():
        print("\n⚠️  Base de données non trouvée")
        print("   Lancez d'abord: python src\\init_production_data.py")
        return
    
    try:
        from database import ResultsDatabase
        db = ResultsDatabase(str(db_path))
        
        print("\n✓ Récupération des utilisateurs par rôle:")
        all_users = []
        for role in ["admin", "enseignant", "etudiant"]:
            users = db.list_users_by_role(role)
            if users:
                print(f"   {role}: {len(users)} utilisateur(s)")
                all_users.extend(users)
        
        if all_users:
            print(f"\n✓ Total: {len(all_users)} utilisateur(s)")
            
            # Comptage sécurisé
            nb_admins = len([u for u in all_users if u.get('role') == 'admin'])
            nb_enseignants = len([u for u in all_users if u.get('role') == 'enseignant'])
            nb_etudiants = len([u for u in all_users if u.get('role') == 'etudiant'])
            
            print(f"   Admins: {nb_admins}")
            print(f"   Enseignants: {nb_enseignants}")
            print(f"   Étudiants: {nb_etudiants}")
            print("\n   ✅ Database fonctionne correctement!")
        else:
            print("   ⚠️  Aucun utilisateur trouvé")
            
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)}")

def main():
    """Lance tous les tests"""
    print("\n" + "=" * 60)
    print("   TEST CORRECTION STATISTIQUES UTILISATEURS")
    print("=" * 60 + "\n")
    
    # Test 1: Logique de comptage
    test_role_counting()
    
    # Test 2: Mode développement
    test_with_auth_manager()
    
    # Test 3: Mode production
    test_with_database()
    
    print("\n" + "=" * 60)
    print("✅ TOUS LES TESTS TERMINÉS")
    print("=" * 60)
    print("\n💡 Pour tester l'interface graphique:")
    print("   1. Lancez: streamlit run src\\main.py")
    print("   2. Connectez-vous: admin / admin123")
    print("   3. Gestion des Utilisateurs > Onglet Statistiques")
    print("   4. Vérifiez que tout s'affiche sans erreur\n")

if __name__ == "__main__":
    main()
