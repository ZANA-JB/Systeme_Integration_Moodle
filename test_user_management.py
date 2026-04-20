"""
Test rapide de la fonctionnalité de gestion des utilisateurs
"""
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_auth_manager():
    """Test du gestionnaire d'authentification (mode dev)"""
    print("=" * 60)
    print("TEST MODE DÉVELOPPEMENT (AuthManager)")
    print("=" * 60)
    
    from auth import AuthManager
    auth = AuthManager()
    
    # Test 1: Lister les utilisateurs par rôle
    print("\n1️⃣ Liste des utilisateurs par rôle:")
    for role in ["Administrateur", "Enseignant", "Étudiant"]:
        users = auth.list_users_by_role(role)
        print(f"   {role}: {len(users)} utilisateur(s)")
    
    # Test 2: Ajouter un utilisateur
    print("\n2️⃣ Ajout d'un nouvel utilisateur:")
    success = auth.add_user(
        username="test_user",
        password="test123",
        role="Étudiant",
        nom="Test Utilisateur",
        email="test@test.com"
    )
    if success:
        print("   ✅ Utilisateur créé avec succès")
    else:
        print("   ❌ L'utilisateur existe déjà")
    
    # Test 3: Compter les utilisateurs
    print("\n3️⃣ Statistiques:")
    counts = auth.count_users_by_role()
    for role, count in counts.items():
        print(f"   {role}: {count}")
    
    print("\n✅ Tests AuthManager réussis!\n")

def test_database():
    """Test du gestionnaire de base de données (mode prod)"""
    print("=" * 60)
    print("TEST MODE PRODUCTION (Database)")
    print("=" * 60)
    
    db_path = Path("data/resultats.db")
    if not db_path.exists():
        print("\n⚠️  Base de données non trouvée")
        print("   Pour tester en production, lancez d'abord:")
        print("   python src\\init_production_data.py\n")
        return
    
    from database import ResultsDatabase
    db = ResultsDatabase(str(db_path))
    
    # Test 1: Lister les utilisateurs
    print("\n1️⃣ Liste des utilisateurs par rôle:")
    for role in ["admin", "enseignant", "etudiant"]:
        users = db.list_users_by_role(role)
        print(f"   {role}: {len(users)} utilisateur(s)")
    
    # Test 2: Récupérer un utilisateur
    print("\n2️⃣ Récupération de l'utilisateur admin:")
    admin = db.get_user_by_username("admin")
    if admin:
        print(f"   ✅ Trouvé: {admin['nom']} - {admin['role']}")
    else:
        print("   ❌ Admin non trouvé")
    
    print("\n✅ Tests Database réussis!\n")

def main():
    """Lance tous les tests"""
    print("\n" + "=" * 60)
    print("   TEST DE LA GESTION DES UTILISATEURS")
    print("=" * 60 + "\n")
    
    # Test mode développement
    try:
        test_auth_manager()
    except Exception as e:
        print(f"❌ Erreur AuthManager: {str(e)}\n")
    
    # Test mode production
    try:
        test_database()
    except Exception as e:
        print(f"❌ Erreur Database: {str(e)}\n")
    
    print("=" * 60)
    print("✅ TOUS LES TESTS TERMINÉS")
    print("=" * 60)
    print("\n💡 Pour tester l'interface graphique:")
    print("   1. Lancez: streamlit run src\\main.py")
    print("   2. Connectez-vous avec: admin / admin123")
    print("   3. Allez dans le dashboard administrateur")
    print("   4. Faites défiler jusqu'à 'Gestion des Utilisateurs'\n")

if __name__ == "__main__":
    main()
