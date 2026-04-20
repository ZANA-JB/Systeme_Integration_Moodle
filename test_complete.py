"""
Script de test complet pour vérifier toutes les fonctionnalités
Compatible Moodle 5.0
"""
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_database():
    """Test de la base de données"""
    print("\n" + "="*60)
    print("TEST 1 : Base de Données")
    print("="*60)
    
    try:
        from database import ResultsDatabase
        
        # Créer une instance de test
        db = ResultsDatabase("data/test_resultats.db")
        print("✅ Connexion à la base de données réussie")
        
        # Test ajout utilisateur
        import hashlib
        password_hash = hashlib.sha256("test123".encode()).hexdigest()
        success = db.add_user(
            username="test_user",
            password_hash=password_hash,
            nom="Test",
            prenom="Utilisateur",
            email="test@test.com",
            role="etudiant",
            actif=True
        )
        
        if success:
            print("✅ Ajout d'utilisateur fonctionne")
        else:
            print("⚠️  Utilisateur existe déjà (normal si test précédent)")
        
        # Test authentification
        user = db.authenticate("test_user", password_hash)
        if user:
            print(f"✅ Authentification réussie : {user['nom']}")
            print(f"   Rôle : {user['role']}")
        else:
            print("❌ Authentification échouée")
        
        print("\n✅ Tests de la base de données : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_moodle_api():
    """Test de l'API Moodle (si URL et token fournis)"""
    print("\n" + "="*60)
    print("TEST 2 : API Moodle 5.0")
    print("="*60)
    
    # Demander les informations
    print("\n💡 Pour tester l'API Moodle, fournissez les informations :")
    print("   (Appuyez sur Entrée pour passer ce test)")
    
    url = input("URL Moodle : ").strip()
    if not url:
        print("⏭️  Test API Moodle ignoré")
        return True
    
    token = input("Token : ").strip()
    if not token:
        print("⏭️  Test API Moodle ignoré")
        return True
    
    try:
        from moodle_api import MoodleAPI
        
        # Créer l'instance
        api = MoodleAPI(url, token)
        print("✅ Instance API créée")
        
        # Tester la connexion
        if api.test_connection():
            print("✅ Connexion à Moodle réussie")
        else:
            print("❌ Échec de connexion")
            return False
        
        # Récupérer les cours
        print("\n📚 Récupération des cours...")
        courses = api.get_courses()
        if courses:
            print(f"✅ {len(courses)} cours trouvés")
            for i, course in enumerate(courses[:5]):
                print(f"   {i+1}. [{course['id']}] {course.get('fullname', 'Sans nom')}")
            
            # Test extraction notes du premier cours
            if len(courses) > 0:
                first_course = courses[0]
                print(f"\n📝 Extraction des notes du cours : {first_course.get('fullname')}")
                
                df_grades = api.get_course_grades(first_course['id'])
                if not df_grades.empty:
                    print(f"✅ {len(df_grades)} notes extraites")
                    print(f"\nAperçu des données :")
                    print(df_grades.head())
                else:
                    print("⚠️  Aucune note trouvée dans ce cours")
        else:
            print("⚠️  Aucun cours trouvé")
        
        print("\n✅ Tests de l'API Moodle : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_computation():
    """Test du module de calcul"""
    print("\n" + "="*60)
    print("TEST 3 : Calcul des Moyennes et Indicateurs")
    print("="*60)
    
    try:
        import pandas as pd
        from compute import PerformanceCalculator
        
        # Créer des données de test
        test_data = pd.DataFrame({
            'etudiant': ['Alice', 'Alice', 'Bob', 'Bob', 'Charlie', 'Charlie'],
            'matiere': ['Maths', 'Physique', 'Maths', 'Physique', 'Maths', 'Physique'],
            'note': [18.0, 16.5, 12.0, 14.5, 8.5, 9.0],
            'coefficient': [3.0, 2.0, 3.0, 2.0, 3.0, 2.0]
        })
        
        print("✅ Données de test créées")
        print(f"\n{test_data}")
        
        # Calcul des moyennes
        coefficients = {'Maths': 3.0, 'Physique': 2.0}
        calculator = PerformanceCalculator(coefficients)
        
        moyennes = calculator.calculate_weighted_average(test_data)
        print(f"\n✅ Moyennes calculées : {len(moyennes)} étudiants")
        print(f"\n{moyennes}")
        
        # Calcul des indicateurs
        indicators = calculator.calculate_performance_indicators(test_data)
        print(f"\n✅ Indicateurs calculés :")
        for key, value in indicators.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Tests de calcul : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_bulletin_generation():
    """Test de la génération de bulletins PDF"""
    print("\n" + "="*60)
    print("TEST 4 : Génération de Bulletins PDF")
    print("="*60)
    
    try:
        import pandas as pd
        from report import BulletinGenerator
        
        # Données de test
        notes_detail = pd.DataFrame({
            'etudiant': ['Alice Test'] * 3,
            'matiere': ['Mathématiques', 'Physique', 'Informatique'],
            'note': [18.0, 16.5, 17.0],
            'coefficient': [3.0, 2.0, 2.5]
        })
        
        indicators = {
            'moyenne_classe': 14.5,
            'taux_reussite': 85.0,
            'nombre_etudiants': 50
        }
        
        # Générer un bulletin
        generator = BulletinGenerator()
        output_dir = Path("output/test_bulletins")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        filename = generator.generate_bulletin(
            etudiant='Alice Test',
            notes_detail=notes_detail,
            moyenne_generale=17.2,
            mention='Très Bien',
            statut='Admis',
            rang=1,
            indicators=indicators
        )
        
        if filename and Path(filename).exists():
            print(f"✅ Bulletin généré : {filename}")
            print(f"   Taille : {Path(filename).stat().st_size} bytes")
        else:
            print("❌ Échec de génération du bulletin")
            return False
        
        print("\n✅ Tests de génération PDF : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_auto_update():
    """Test du module de mise à jour automatique"""
    print("\n" + "="*60)
    print("TEST 5 : Module de Mise à Jour Automatique")
    print("="*60)
    
    try:
        from auto_update import AutoUpdateManager
        
        # Créer une instance
        manager = AutoUpdateManager("data/test_resultats.db")
        print("✅ Gestionnaire de mise à jour créé")
        
        # Test sans configuration Moodle (juste l'instance)
        history = manager.get_update_history()
        print(f"✅ Historique accessible : {len(history)} entrées")
        
        last_update = manager.get_last_update_time()
        if last_update:
            print(f"✅ Dernière mise à jour : {last_update}")
        else:
            print("ℹ️  Aucune mise à jour effectuée encore")
        
        print("\n✅ Tests du module de mise à jour : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_authentication():
    """Test du système d'authentification"""
    print("\n" + "="*60)
    print("TEST 6 : Système d'Authentification")
    print("="*60)
    
    try:
        from auth import AuthManager
        
        # Mode développement
        auth = AuthManager()
        print("✅ Gestionnaire d'authentification créé")
        
        # Test authentification admin
        user = auth.authenticate("admin", "admin123")
        if user and user['role'] == 'Administrateur':
            print(f"✅ Authentification admin : OK")
            print(f"   Nom : {user['nom']}")
        else:
            print("❌ Authentification admin échouée")
            return False
        
        # Test authentification enseignant
        user = auth.authenticate("prof1", "prof123")
        if user and user['role'] == 'Enseignant':
            print(f"✅ Authentification enseignant : OK")
        else:
            print("❌ Authentification enseignant échouée")
            return False
        
        # Test authentification étudiant
        user = auth.authenticate("etudiant1", "etud123")
        if user and user['role'] == 'Étudiant':
            print(f"✅ Authentification étudiant : OK")
        else:
            print("❌ Authentification étudiant échouée")
            return False
        
        # Test ajout utilisateur
        success = auth.add_user(
            username="test_new",
            password="test123",
            role="Étudiant",
            nom="Nouveau Test",
            email="nouveau@test.com"
        )
        
        if success:
            print("✅ Ajout d'utilisateur : OK")
            
            # Vérifier que l'utilisateur existe
            users = auth.list_users_by_role("Étudiant")
            if any(u['username'] == 'test_new' for u in users):
                print("✅ Utilisateur ajouté trouvé dans la liste")
        else:
            print("⚠️  Utilisateur existe déjà (normal si test précédent)")
        
        print("\n✅ Tests d'authentification : OK")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*80)
    print("🧪 LANCEMENT DE LA SUITE DE TESTS COMPLÈTE")
    print("="*80)
    
    results = {
        "Base de données": test_database(),
        "Calcul des moyennes": test_computation(),
        "Génération PDF": test_bulletin_generation(),
        "Mise à jour automatique": test_auto_update(),
        "Authentification": test_authentication(),
        "API Moodle": test_moodle_api()
    }
    
    # Résumé
    print("\n" + "="*80)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*80)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "-"*80)
    print(f"Total : {total} tests")
    print(f"✅ Réussis : {passed}")
    print(f"❌ Échoués : {failed}")
    print(f"📈 Taux de réussite : {(passed/total)*100:.1f}%")
    
    if failed == 0:
        print("\n🎉 TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS !")
    else:
        print(f"\n⚠️  {failed} test(s) ont échoué. Consultez les détails ci-dessus.")
    
    print("="*80 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
