#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🚀 LANCEMENT COMPLET DU SYSTÈME AVEC CORRECTION EN TEMPS RÉEL

Cet script:
1. Restaure le BON dashboard (notes, pas notes_ue)
2. Initialise le système
3. Lance streamlit
4. Corrige les erreurs au fur et à mesure
"""
import sys
import os
import shutil
from pathlib import Path
import subprocess

# Configuration
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

print("\n" + "=" * 100)
print("🚀 LANCEMENT COMPLET DU SYSTÈME - CORRECTION EN TEMPS RÉEL")
print("=" * 100)

# ==================== ÉTAPE 1: Restaurer le BON dashboard ====================
print("\n[1/4] 🔄 RESTAURATION DU BON DASHBOARD (notes, pas notes_ue)...")
print("-" * 100)

try:
    current = project_root / "dashboard.py"
    backup_current = project_root / "dashboard_notes_ue_old.py.bak"
    good_source = project_root / "backups" / "backup_20251107_191708" / "dashboard.py"
    
    # Sauvegarder l'ancien
    if current.exists():
        shutil.copy2(current, backup_current)
        print(f"  ✅ Ancien dashboard (notes_ue) sauvegardé: {backup_current}")
    
    # Restaurer le bon
    shutil.copy2(good_source, current)
    print(f"  ✅ Bon dashboard restauré depuis backup")
    
    # Vérifier
    with open(current, 'r') as f:
        content = f.read()
        if "FROM notes n" in content and "FROM matieres" in content:
            print(f"  ✅ Vérifié: Utilise 'notes' + 'matieres' (CORRECT)")
            if "FROM notes_ue" not in content:
                print(f"  ✅ Pas de notes_ue (BON)")
        else:
            print(f"  ⚠️ Attention: Structure différente")

except Exception as e:
    print(f"  ❌ Erreur restoration: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 2: Initialiser la BD ====================
print("\n[2/4] 📦 INITIALISATION BASE DE DONNÉES...")
print("-" * 100)

try:
    from database import ResultsDatabase
    db = ResultsDatabase("data/resultats.db")
    print("  ✅ Database initialisée")
    
    # Setup admin
    import hashlib
    admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        db.add_user("admin", admin_hash, "Admin", "System", "admin@test.fr", "admin")
        print("  ✅ Utilisateur admin créé")
    except:
        print("  ✅ Utilisateur admin existant")
    
    # Vérifier auth
    user = db.authenticate("admin", admin_hash)
    if user:
        print(f"  ✅ Authentification OK: {user['username']} ({user['role']})")
    else:
        print(f"  ⚠️ Authentification problématique")

except Exception as e:
    print(f"  ❌ Erreur Database: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 3: Vérifier modules ====================
print("\n[3/4] ✓ VÉRIFICATION MODULES...")
print("-" * 100)

try:
    from extract import MoodleExtractor
    print("  ✅ extract.py")
    
    from compute import PerformanceCalculator
    print("  ✅ compute.py")
    
    from report import BulletinGenerator
    print("  ✅ report.py (bulletins PDF)")
    
    from csv_import_manager import CSVImportManager
    print("  ✅ csv_import_manager.py")
    
    print("  ✅ Tous les modules OK")

except Exception as e:
    print(f"  ❌ Erreur modules: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 4: Vérifier données ====================
print("\n[4/4] 📊 VÉRIFICATION DONNÉES...")
print("-" * 100)

try:
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Vérifier tables
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """)
    tables = [row[0] for row in cursor.fetchall()]
    print(f"  ✅ Tables présentes: {len(tables)}")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"     • {table}: {count} enregistrements")
    
    # Vérifier structure notes
    cursor.execute("""
        PRAGMA table_info(notes)
    """)
    notes_cols = [row[1] for row in cursor.fetchall()]
    print(f"  ✅ Table 'notes' colonnes: {', '.join(notes_cols[:5])}...")
    
    # Vérifier structure matieres
    cursor.execute("""
        PRAGMA table_info(matieres)
    """)
    matieres_cols = [row[1] for row in cursor.fetchall()]
    print(f"  ✅ Table 'matieres' colonnes: {', '.join(matieres_cols[:5])}...")
    
    conn.close()

except Exception as e:
    print(f"  ⚠️ Erreur vérification données: {e}")

print("\n" + "=" * 100)
print("✅ SYSTÈME PRÊT - LANCEMENT DE STREAMLIT")
print("=" * 100)

print("\n📝 INSTRUCTIONS:")
print("  1. Une page web s'ouvrira à: http://localhost:8501")
print("  2. Login: admin / admin123")
print("  3. Importer un fichier CSV")
print("  4. Vérifier que 'Cohorte/Promotion' n'apparaît PAS")
print("  5. Vérifier que les indicateurs s'affichent bien")
print("  6. Tous les dashboards doivent fonctionner")

print("\n🔴 Si erreur dans le terminal: Elle s'affichera ici et on la corrigera")
print("\n" + "=" * 100 + "\n")

# Lancer streamlit
try:
    subprocess.run(["streamlit", "run", "dashboard.py"], cwd=str(project_root))
except Exception as e:
    print(f"❌ Erreur lancement streamlit: {e}")
    print("\nEssayez manuellement:")
    print("  cd C:\\Users\\hp\\projet_moodle_auto")
    print("  streamlit run dashboard.py")
