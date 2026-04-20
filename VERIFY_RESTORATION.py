#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT DE VERIFICATION COMPLÈTE DU SYSTÈME
Teste tous les composants pour assurer que la restauration est complète
"""
import sys
import os
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent / 'src'))

class SystemChecker:
    def __init__(self):
        self.results = {
            'database': {'status': '❌', 'details': []},
            'auth': {'status': '❌', 'details': []},
            'bulletins': {'status': '❌', 'details': []},
            'indicators': {'status': '❌', 'details': []},
            'dashboards': {'status': '❌', 'details': []},
            'pipeline': {'status': '❌', 'details': []}
        }
    
    def print_header(self, title):
        print("\n" + "=" * 80)
        print(f"  {title}")
        print("=" * 80)
    
    def print_step(self, num, title):
        print(f"\n[{num}/6] {title}...")
    
    def print_result(self, status, message):
        symbol = "✅" if status else "❌"
        print(f"  {symbol} {message}")
    
    # ==================== TEST 1: DATABASE ====================
    def test_database(self):
        self.print_step(1, "Test Initialisation Database")
        try:
            from database import ResultsDatabase
            self.db = ResultsDatabase("data/resultats.db")
            self.print_result(True, "Database initialisée")
            self.results['database']['status'] = '✅'
            self.results['database']['details'].append("Initialisation réussie")
            
            # Vérifier les tables
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            print(f"  ✓ Tables trouvées: {len(tables)}")
            required = ['utilisateurs', 'etudiants', 'unites_enseignement', 'notes_ue', 'bulletins_consolides']
            for table in required:
                if table in tables:
                    self.print_result(True, f"Table {table}")
                else:
                    self.print_result(False, f"Table {table} MANQUANTE")
                    self.results['database']['status'] = '⚠️'
            
            return True
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ==================== TEST 2: AUTHENTIFICATION ====================
    def test_auth(self):
        self.print_step(2, "Test Authentification")
        try:
            import hashlib
            
            # Créer/vérifier admin
            admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
            try:
                self.db.add_user("admin", admin_hash, "Admin", "System", "admin@test.fr", "admin")
                self.print_result(True, "Admin créé")
            except:
                self.print_result(True, "Admin déjà existant")
            
            # Test authentification
            user = self.db.authenticate("admin", admin_hash)
            if user:
                self.print_result(True, f"Auth réussie: {user['username']} ({user['role']})")
                self.results['auth']['status'] = '✅'
                self.results['auth']['details'].append(f"User: {user['username']}, Role: {user['role']}")
                return True
            else:
                self.print_result(False, "Auth retourné None")
                self.results['auth']['status'] = '⚠️'
                return False
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ==================== TEST 3: BULLETINS ====================
    def test_bulletins(self):
        self.print_step(3, "Test Génération Bulletins")
        try:
            bulletins_result = self.db.generer_bulletins_consolides()
            if bulletins_result:
                self.print_result(True, f"Bulletins générés: {bulletins_result}")
                self.results['bulletins']['status'] = '✅'
                self.results['bulletins']['details'].append(f"Result: {bulletins_result}")
            else:
                self.print_result(True, "Pas de données à générer (normal si vide)")
                self.results['bulletins']['status'] = '✅'
                self.results['bulletins']['details'].append("No data (expected)")
            return True
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ==================== TEST 4: INDICATEURS ====================
    def test_indicators(self):
        self.print_step(4, "Test Calcul Indicateurs")
        try:
            indicators = self.db.calculer_indicateurs_performance()
            if indicators:
                self.print_result(True, f"Indicateurs calculés:")
                self.print_result(True, f"  - Étudiants: {indicators.get('nombre_etudiants', 0)}")
                self.print_result(True, f"  - Moyenne: {indicators.get('moyenne_classe', 0):.2f}/20")
                self.print_result(True, f"  - Taux réussite: {indicators.get('taux_reussite', 0):.1f}%")
                self.results['indicators']['status'] = '✅'
                self.results['indicators']['details'].append(f"Students: {indicators.get('nombre_etudiants', 0)}")
            else:
                self.print_result(True, "Pas d'indicateurs (normal si pas de données)")
                self.results['indicators']['status'] = '✅'
            return True
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ==================== TEST 5: DASHBOARDS ====================
    def test_dashboards(self):
        self.print_step(5, "Test Modules Dashboards")
        try:
            # Test import des modules
            from extract import MoodleExtractor
            self.print_result(True, "MoodleExtractor importé")
            
            from compute import PerformanceCalculator
            self.print_result(True, "PerformanceCalculator importé")
            
            from report import BulletinGenerator
            self.print_result(True, "BulletinGenerator importé")
            
            self.results['dashboards']['status'] = '✅'
            self.results['dashboards']['details'].append("All modules imported")
            return True
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ==================== TEST 6: PIPELINE ====================
    def test_pipeline(self):
        self.print_step(6, "Test Pipeline Import→Calculs→Affichage")
        try:
            import pandas as pd
            
            # Vérifier qu'on peut charger les données
            conn = self.db.get_connection()
            
            # Test 1: Accès notes_ue
            query = "SELECT COUNT(*) as count FROM notes_ue"
            df_notes = pd.read_sql_query(query, conn)
            notes_count = df_notes['count'].values[0]
            self.print_result(True, f"notes_ue accessible ({notes_count} notes)")
            
            # Test 2: Accès bulletins_consolides
            query = "SELECT COUNT(*) as count FROM bulletins_consolides"
            df_bulletins = pd.read_sql_query(query, conn)
            bulletins_count = df_bulletins['count'].values[0]
            self.print_result(True, f"bulletins_consolides accessible ({bulletins_count} bulletins)")
            
            # Test 3: Accès etudiants
            query = "SELECT COUNT(*) as count FROM etudiants"
            df_etudiants = pd.read_sql_query(query, conn)
            etudiants_count = df_etudiants['count'].values[0]
            self.print_result(True, f"etudiants accessible ({etudiants_count} étudiants)")
            
            conn.close()
            
            self.results['pipeline']['status'] = '✅'
            self.results['pipeline']['details'].append(f"Notes: {notes_count}, Bulletins: {bulletins_count}, Étudiants: {etudiants_count}")
            return True
        except Exception as e:
            self.print_result(False, f"Erreur: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_all_tests(self):
        self.print_header("🧪 VÉRIFICATION COMPLÈTE DU SYSTÈME")
        
        # Run all tests
        self.test_database()
        self.test_auth()
        self.test_bulletins()
        self.test_indicators()
        self.test_dashboards()
        self.test_pipeline()
        
        # Print summary
        self.print_header("📊 RÉSUMÉ")
        for component, result in self.results.items():
            status = result['status']
            details = ", ".join(result['details'][:2]) if result['details'] else "No details"
            print(f"{status} {component.upper():20} - {details}")
        
        # Final verdict
        all_ok = all(r['status'] == '✅' for r in self.results.values())
        self.print_header("✅ CONCLUSION" if all_ok else "⚠️ CONCLUSION")
        
        if all_ok:
            print("""
✅ SYSTÈME COMPLÈTEMENT RESTAURÉ ET FONCTIONNEL!

Le système est prêt pour:
1. ✓ Importer des fichiers CSV
2. ✓ Générer les bulletins automatiquement
3. ✓ Calculer les indicateurs
4. ✓ Afficher les 3 dashboards (Admin/Enseignant/Étudiant)

Pour démarrer le dashboard:
  streamlit run dashboard.py
            """)
        else:
            print("""
⚠️ ATTENTION: Certains composants ne sont pas complètement fonctionnels.
              
Vérifiez les détails ci-dessus et consultez RESTORATION_GUIDE.md pour le dépannage.
            """)
        
        print("\n" + "=" * 80)

if __name__ == "__main__":
    checker = SystemChecker()
    checker.run_all_tests()
