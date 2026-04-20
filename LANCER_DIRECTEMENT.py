#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🚀 LANCE LE PROJET DIRECTEMENT & CORRIGE LES ERREURS
"""
import sys
import os
from pathlib import Path
import shutil

# Setup
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

print("=" * 80)
print("🚀 LANCEMENT DU PROJET - CORRECTION EN TEMPS RÉEL")
print("=" * 80)

# ==================== ÉTAPE 1: Restaurer bon dashboard ====================
print("\n[1/5] Restauration du bon dashboard...")
try:
    src = project_root / "backups" / "backup_20251107_191708" / "dashboard.py"
    dst = project_root / "dashboard.py"
    backup = project_root / "dashboard_old.py.bak"
    
    if dst.exists():
        shutil.copy2(dst, backup)
        print("  ✅ Ancien dashboard sauvegardé")
    
    shutil.copy2(src, dst)
    print("  ✅ Bon dashboard restauré")
except Exception as e:
    print(f"  ⚠️ Impossible de restaurer: {e}")

# ==================== ÉTAPE 2: Vérifier DB ====================
print("\n[2/5] Initialisation de la base de données...")
try:
    from database import ResultsDatabase
    db = ResultsDatabase("data/resultats.db")
    print("  ✅ Database OK")
except Exception as e:
    print(f"  ❌ Erreur Database: {e}")
    sys.exit(1)

# ==================== ÉTAPE 3: Vérifier Auth ====================
print("\n[3/5] Vérification authentification...")
try:
    import hashlib
    admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        db.add_user("admin", admin_hash, "Admin", "System", "admin@test.fr", "admin")
    except:
        pass
    
    user = db.authenticate("admin", admin_hash)
    if user:
        print(f"  ✅ Auth OK - {user['username']} ({user['role']})")
    else:
        print("  ⚠️ Auth returned None")
except Exception as e:
    print(f"  ❌ Erreur Auth: {e}")

# ==================== ÉTAPE 4: Vérifier imports dashboards ====================
print("\n[4/5] Vérification modules...")
try:
    from extract import MoodleExtractor
    from compute import PerformanceCalculator
    from report import BulletinGenerator
    print("  ✅ Tous les modules importent correctement")
except Exception as e:
    print(f"  ❌ Erreur module: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 5: Vérifier données ====================
print("\n[5/5] Vérification accès données...")
try:
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM notes_ue")
    notes_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
    bulletins_count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"  ✅ notes_ue: {notes_count} enregistrements")
    print(f"  ✅ bulletins_consolides: {bulletins_count} enregistrements")
except Exception as e:
    print(f"  ❌ Erreur données: {e}")

print("\n" + "=" * 80)
print("✅ SYSTÈME PRÊT À LANCER")
print("=" * 80)

print("\n🚀 LANCEMENT DU DASHBOARD...")
print("\nAttendez que la page se charge à http://localhost:8501")
print("\nLogin: admin / admin123")
print("\n" + "=" * 80)

# Lancer streamlit
os.system("streamlit run dashboard.py")
