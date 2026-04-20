"""
Script de test pour vérifier le mode production
"""
import sys
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("=" * 60)
print("TEST DE CHARGEMENT DES MODULES")
print("=" * 60)
print()

# Test 1: Import database.py
print("1. Test import database.py...")
try:
    from database import ResultsDatabase
    print("   ✅ database.py importé avec succès")
except Exception as e:
    print(f"   ❌ ERREUR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Création de l'instance
print()
print("2. Test création de ResultsDatabase...")
try:
    db = ResultsDatabase()
    print("   ✅ ResultsDatabase créée avec succès")
except Exception as e:
    print(f"   ❌ ERREUR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Vérifier les méthodes
print()
print("3. Test présence des méthodes...")
required_methods = [
    'add_user',
    'authenticate',
    'get_user_by_username',
    'update_password',
    'list_users_by_role',
    'log_connexion'
]

all_ok = True
for method in required_methods:
    if hasattr(db, method):
        print(f"   ✅ {method}() existe")
    else:
        print(f"   ❌ {method}() MANQUANTE")
        all_ok = False

if not all_ok:
    print()
    print("❌ Certaines méthodes sont manquantes!")
    sys.exit(1)

# Test 4: Test création admin
print()
print("4. Test création d'un utilisateur test...")
try:
    import hashlib
    pwd_hash = hashlib.sha256("test123".encode()).hexdigest()
    
    # Supprimer l'utilisateur test s'il existe
    try:
        import sqlite3
        conn = sqlite3.connect("data/resultats.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM utilisateurs WHERE username = 'test_user'")
        conn.commit()
        conn.close()
    except:
        pass
    
    success = db.add_user(
        username="test_user",
        password_hash=pwd_hash,
        nom="Test",
        prenom="User",
        email="test@test.com",
        role="admin"
    )
    
    if success:
        print("   ✅ Utilisateur test créé")
    else:
        print("   ⚠️ Utilisateur existe déjà (normal)")
    
except Exception as e:
    print(f"   ❌ ERREUR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Test authentification
print()
print("5. Test authentification...")
try:
    import hashlib
    pwd_hash = hashlib.sha256("test123".encode()).hexdigest()
    
    user = db.authenticate("test_user", pwd_hash)
    
    if user:
        print(f"   ✅ Authentification réussie: {user['username']}")
    else:
        print("   ❌ Authentification échouée")
        sys.exit(1)
    
except Exception as e:
    print(f"   ❌ ERREUR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Nettoyage
print()
print("6. Nettoyage...")
try:
    import sqlite3
    conn = sqlite3.connect("data/resultats.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM utilisateurs WHERE username = 'test_user'")
    conn.commit()
    conn.close()
    print("   ✅ Nettoyage effectué")
except Exception as e:
    print(f"   ⚠️ Nettoyage partiel: {str(e)}")

print()
print("=" * 60)
print("✅ TOUS LES TESTS PASSÉS - SYSTÈME PRÊT POUR LA PRODUCTION")
print("=" * 60)
print()
print("Pour passer en mode production:")
print("  1. set PRODUCTION_MODE=true")
print("  2. python -m streamlit run src\\main.py")
print()
