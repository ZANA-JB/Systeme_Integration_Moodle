"""
Script de diagnostic rapide pour vérifier les rôles des utilisateurs
"""
import sqlite3
from pathlib import Path

def verifier_roles_production():
    """Vérifie les rôles dans la base de données de production"""
    db_path = Path("data/resultats.db")
    
    if not db_path.exists():
        print("❌ Base de données non trouvée: data/resultats.db")
        print("💡 Lancez d'abord: python src\\init_production_data.py")
        return
    
    print("=" * 60)
    print("   VÉRIFICATION DES RÔLES - MODE PRODUCTION")
    print("=" * 60)
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Récupérer tous les utilisateurs
        cursor.execute('SELECT username, nom, prenom, role, actif FROM utilisateurs ORDER BY role, username')
        users = cursor.fetchall()
        
        if not users:
            print("\n⚠️  Aucun utilisateur dans la base de données")
            conn.close()
            return
        
        print(f"\n📊 Total utilisateurs: {len(users)}")
        print("\n" + "-" * 60)
        
        # Grouper par rôle
        roles = {}
        for user in users:
            username, nom, prenom, role, actif = user
            if role not in roles:
                roles[role] = []
            roles[role].append({
                'username': username,
                'nom': nom,
                'prenom': prenom,
                'actif': actif
            })
        
        # Afficher par rôle
        role_icons = {
            'admin': '👨‍💼',
            'enseignant': '👨‍🏫',
            'etudiant': '🎓'
        }
        
        role_names = {
            'admin': 'ADMINISTRATEURS',
            'enseignant': 'ENSEIGNANTS',
            'etudiant': 'ÉTUDIANTS'
        }
        
        for role, users_list in sorted(roles.items()):
            icon = role_icons.get(role, '👤')
            name = role_names.get(role, role.upper())
            print(f"\n{icon} {name} ({len(users_list)}):")
            print("-" * 60)
            
            for user in users_list:
                status = "✅ Actif" if user['actif'] else "❌ Inactif"
                full_name = f"{user['prenom']} {user['nom']}" if user['prenom'] else user['nom']
                print(f"   {status} | @{user['username']:<15} | {full_name}")
        
        # Résumé
        print("\n" + "=" * 60)
        print("RÉSUMÉ:")
        for role, users_list in sorted(roles.items()):
            icon = role_icons.get(role, '👤')
            name = role_names.get(role, role)
            print(f"   {icon} {name}: {len(users_list)}")
        
        # Vérification des problèmes
        print("\n" + "=" * 60)
        print("DIAGNOSTIC:")
        
        if len(roles) == 1 and 'etudiant' in roles:
            print("   ⚠️  PROBLÈME DÉTECTÉ: Tous les utilisateurs sont des étudiants!")
            print("   💡 Vérifiez la création d'utilisateurs dans le dashboard")
        elif len(roles) == 1:
            print(f"   ⚠️  Un seul rôle trouvé: {list(roles.keys())[0]}")
        else:
            print("   ✅ Plusieurs rôles détectés - OK")
        
        # Compter les actifs/inactifs
        actifs = sum([len([u for u in users_list if u['actif']]) for users_list in roles.values()])
        inactifs = len(users) - actifs
        print(f"   ✅ Utilisateurs actifs: {actifs}")
        print(f"   {'⚠️ ' if inactifs > 0 else '✅'} Utilisateurs inactifs: {inactifs}")
        
        conn.close()
        print("\n" + "=" * 60)
        print("✅ Vérification terminée")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Erreur: {str(e)}")
        import traceback
        traceback.print_exc()

def verifier_roles_developpement():
    """Vérifie les rôles en mode développement"""
    print("\n" + "=" * 60)
    print("   VÉRIFICATION DES RÔLES - MODE DÉVELOPPEMENT")
    print("=" * 60)
    
    try:
        import sys
        sys.path.insert(0, 'src')
        from auth import AuthManager
        
        auth = AuthManager()
        
        print(f"\n📊 Informations AuthManager:")
        print(f"   Total utilisateurs: {len(auth.users)}")
        
        # Compter par rôle
        roles = {}
        for username, user in auth.users.items():
            role = user['role']
            if role not in roles:
                roles[role] = []
            roles[role].append({
                'username': username,
                'nom': user['nom']
            })
        
        print("\n" + "-" * 60)
        
        role_icons = {
            'Administrateur': '👨‍💼',
            'Enseignant': '👨‍🏫',
            'Étudiant': '🎓'
        }
        
        for role, users_list in sorted(roles.items()):
            icon = role_icons.get(role, '👤')
            print(f"\n{icon} {role.upper()} ({len(users_list)}):")
            print("-" * 60)
            
            for user in users_list:
                print(f"   @{user['username']:<15} | {user['nom']}")
        
        print("\n" + "=" * 60)
        print("RÉSUMÉ:")
        for role, users_list in sorted(roles.items()):
            icon = role_icons.get(role, '👤')
            print(f"   {icon} {role}: {len(users_list)}")
        
        print("\n" + "=" * 60)
        print("✅ Vérification terminée")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Erreur: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """Lance les vérifications"""
    print("\n" + "=" * 60)
    print("   DIAGNOSTIC DES RÔLES UTILISATEURS")
    print("=" * 60 + "\n")
    
    # Vérifier le mode
    env_path = Path(".env")
    production_mode = False
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            content = f.read()
            if 'PRODUCTION_MODE=true' in content:
                production_mode = True
    
    if production_mode:
        print("🚀 Mode détecté: PRODUCTION")
        verifier_roles_production()
    else:
        print("🔧 Mode détecté: DÉVELOPPEMENT")
        verifier_roles_developpement()
    
    print("\n💡 CONSEIL:")
    print("   Si les rôles ne sont pas corrects, vérifiez:")
    print("   1. Le formulaire de création d'utilisateur")
    print("   2. La méthode add_user() dans database.py ou auth.py")
    print("   3. L'ordre des paramètres lors de l'appel\n")

if __name__ == "__main__":
    main()
