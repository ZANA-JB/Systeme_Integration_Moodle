#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test du pipeline complet: Import → Calculs → Affichage
"""
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("=" * 80)
print("🧪 TEST COMPLET PIPELINE IMPORT → CALCULS → AFFICHAGE")
print("=" * 80)

# ==================== ÉTAPE 1: Init Database ====================
print("\n[1/5] Initialisation de la base de données...")
try:
    from database import ResultsDatabase
    db = ResultsDatabase("data/resultats.db")
    print("✅ Database OK")
except Exception as e:
    print(f"❌ Erreur database: {e}")
    sys.exit(1)

# ==================== ÉTAPE 2: Setup utilisateur ====================
print("\n[2/5] Setup utilisateur admin...")
try:
    import hashlib
    admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        db.add_user("admin", admin_hash, "Admin", "System", "admin@test.fr", "admin")
        print("✅ Admin créé/existant")
    except:
        print("✅ Admin déjà existant")
    
    user = db.authenticate("admin", admin_hash)
    if user:
        print(f"✅ Auth OK: {user['username']} ({user['role']})")
    else:
        print("⚠️ Auth returned None")
except Exception as e:
    print(f"❌ Erreur setup: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 3: Test Import & Bulletins ====================
print("\n[3/5] Test des bulletins consolidés...")
try:
    bulletins = db.generer_bulletins_consolides()
    print(f"✅ Bulletins: {bulletins}")
except Exception as e:
    print(f"❌ Erreur bulletins: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 4: Test Indicateurs ====================
print("\n[4/5] Test des indicateurs de performance...")
try:
    indicators = db.calculer_indicateurs_performance()
    if indicators:
        print(f"✅ Indicateurs calculés:")
        print(f"   - Nombre d'étudiants: {indicators.get('nombre_etudiants', 0)}")
        print(f"   - Moyenne classe: {indicators.get('moyenne_classe', 0)}")
        print(f"   - Taux réussite: {indicators.get('taux_reussite', 0)}%")
        print(f"   - Taux excellence: {indicators.get('taux_excellence', 0)}%")
    else:
        print("⚠️ Pas d'indicateurs (normal si aucune donnée)")
except Exception as e:
    print(f"❌ Erreur indicateurs: {e}")
    import traceback
    traceback.print_exc()

# ==================== ÉTAPE 5: Test affichage données ====================
print("\n[5/5] Test accès aux données pour affichage...")
try:
    import pandas as pd
    
    conn = db.get_connection()
    query = """
    SELECT COUNT(*) as count, 'notes_ue' as table_name FROM notes_ue
    UNION ALL
    SELECT COUNT(*), 'bulletins_consolides' FROM bulletins_consolides
    UNION ALL
    SELECT COUNT(*), 'etudiants' FROM etudiants
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print("✅ État des tables:")
    for _, row in df.iterrows():
        print(f"   - {row['table_name']}: {row['count']} enregistrements")
    
except Exception as e:
    print(f"❌ Erreur accès données: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("✅ TEST TERMINÉ")
print("=" * 80)
print("\nProchaines étapes:")
print("1. Importer un fichier CSV via le dashboard")
print("2. Vérifier que les données s'affichent correctement")
print("3. Tester les 3 dashboards (admin, enseignant, étudiant)")
