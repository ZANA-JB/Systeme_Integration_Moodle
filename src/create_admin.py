"""
Script pour créer le compte administrateur initial
À exécuter une seule fois lors du passage en production
"""
import hashlib
import sys
from pathlib import Path

# Ajouter le répertoire src au path si nécessaire
sys.path.insert(0, str(Path(__file__).parent))

from database import ResultsDatabase


def hash_password(password: str) -> str:
    """Hashe un mot de passe avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_admin():
    """Crée le compte administrateur initial"""
    print("=" * 60)
    print("CRÉATION DU COMPTE ADMINISTRATEUR INITIAL")
    print("=" * 60)
    print()
    
    # Initialiser la base de données
    print("📦 Initialisation de la base de données...")
    db = ResultsDatabase()
    print()
    
    # Informations de l'administrateur
    print("📝 Configuration du compte administrateur:")
    print()
    
    username = input("Nom d'utilisateur [admin]: ").strip() or "admin"
    password = input("Mot de passe [admin123]: ").strip() or "admin123"
    nom = input("Nom complet [Administrateur]: ").strip() or "Administrateur"
    email = input("Email [admin@school.com]: ").strip() or "admin@school.com"
    
    print()
    print("🔐 Hachage du mot de passe...")
    password_hash = hash_password(password)
    
    print("💾 Création du compte...")
    success = db.add_user(
        username=username,
        password_hash=password_hash,
        nom=nom,
        email=email,
        role="admin"
    )
    
    print()
    if success:
        print("✅ Compte administrateur créé avec succès!")
        print()
        print("=" * 60)
        print("INFORMATIONS DE CONNEXION:")
        print("=" * 60)
        print(f"  Username : {username}")
        print(f"  Password : {password}")
        print(f"  Nom      : {nom}")
        print(f"  Email    : {email}")
        print(f"  Rôle     : Administrateur")
        print("=" * 60)
        print()
        print("⚠️  IMPORTANT: Changez le mot de passe après la première connexion!")
        print()
    else:
        print("❌ Erreur: Le compte administrateur existe déjà!")
        print()
        print("💡 Pour réinitialiser, supprimez le fichier data/resultats.db")
        print("   et relancez ce script.")
    
    print()


def create_demo_users():
    """Crée des utilisateurs de démonstration"""
    print()
    create_demo = input("Voulez-vous créer des utilisateurs de démonstration? (o/N): ").strip().lower()
    
    if create_demo == 'o':
        print()
        print("📝 Création d'utilisateurs de démonstration...")
        db = ResultsDatabase()
        
        # Enseignants
        demo_users = [
            {
                'username': 'prof1',
                'password': 'prof123',
                'nom': 'Martin',
                'prenom': 'Jean',
                'email': 'j.martin@school.com',
                'role': 'enseignant'
            },
            {
                'username': 'prof2',
                'password': 'prof123',
                'nom': 'Dubois',
                'prenom': 'Marie',
                'email': 'm.dubois@school.com',
                'role': 'enseignant'
            },
            # Étudiants
            {
                'username': 'etudiant1',
                'password': 'etud123',
                'nom': 'Dupont',
                'prenom': 'Jean',
                'email': 'jean.dupont@student.com',
                'role': 'etudiant'
            },
            {
                'username': 'etudiant2',
                'password': 'etud123',
                'nom': 'Martin',
                'prenom': 'Marie',
                'email': 'marie.martin@student.com',
                'role': 'etudiant'
            },
            {
                'username': 'etudiant3',
                'password': 'etud123',
                'nom': 'Bernard',
                'prenom': 'Sophie',
                'email': 'sophie.bernard@student.com',
                'role': 'etudiant'
            }
        ]
        
        created = 0
        for user in demo_users:
            password_hash = hash_password(user['password'])
            success = db.add_user(
                username=user['username'],
                password_hash=password_hash,
                nom=user['nom'],
                prenom=user.get('prenom'),
                email=user['email'],
                role=user['role']
            )
            if success:
                created += 1
                print(f"  ✓ {user['username']} ({user['role']})")
        
        print()
        print(f"✅ {created} utilisateur(s) de démonstration créé(s)")
        print()
        print("Identifiants créés:")
        print("  - Enseignants: prof1/prof123, prof2/prof123")
        print("  - Étudiants: etudiant1/etud123, etudiant2/etud123, etudiant3/etud123")
        print()


if __name__ == "__main__":
    try:
        create_admin()
        create_demo_users()
        
        print("🎉 Configuration terminée!")
        print()
        print("📌 Prochaines étapes:")
        print("  1. Modifiez src/main.py pour utiliser database.py")
        print("  2. Lancez l'application: python -m streamlit run src/main.py")
        print("  3. Connectez-vous avec le compte admin créé")
        print()
        
    except KeyboardInterrupt:
        print()
        print("⚠️  Opération annulée par l'utilisateur")
    except Exception as e:
        print()
        print(f"❌ Erreur: {str(e)}")
        import traceback
        traceback.print_exc()
