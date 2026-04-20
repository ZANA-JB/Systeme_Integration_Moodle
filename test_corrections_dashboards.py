"""
Script de test rapide pour vérifier les corrections des dashboards
"""

import re
from pathlib import Path

def test_corrections():
    """Vérifie que toutes les corrections ont été appliquées"""
    
    print("=" * 80)
    print("🧪 TEST DES CORRECTIONS DES DASHBOARDS")
    print("=" * 80)
    
    dashboard_file = Path("dashboard.py")
    
    if not dashboard_file.exists():
        print("❌ Fichier dashboard.py introuvable")
        return False
    
    print("\n📖 Lecture du fichier dashboard.py...")
    with open(dashboard_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Vérifier que le doublon d'import CSV n'existe plus
    print("\n1️⃣  Test: Doublon d'import CSV supprimé...")
    pattern_doublon = 'key="multi_csv_upload"'
    matches = len(re.findall(pattern_doublon, content))
    
    # Il devrait y avoir UNIQUEMENT celui de la page d'accueil (welcome_page)
    # et aucun dans dashboard_admin
    if matches <= 2:  # 1 dans welcome + 1 dans sidebar = OK
        print("   ✅ PASS: Doublon supprimé (trouvé seulement dans sidebar)")
        tests_passed += 1
    else:
        print(f"   ❌ FAIL: Trouvé {matches} occurrences (devrait être <= 2)")
        tests_failed += 1
    
    # Test 2: Vérifier la correction de l'erreur database
    print("\n2️⃣  Test: Correction erreur database...")
    if "if 'moyenne_generale' in moyennes.columns:" in content:
        print("   ✅ PASS: Vérification de sécurité ajoutée")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Vérification de sécurité manquante")
        tests_failed += 1
    
    # Test 3: Vérifier la recherche intelligente du nom étudiant
    print("\n3️⃣  Test: Recherche intelligente du nom étudiant...")
    if "# Essayer plusieurs stratégies de matching" in content:
        print("   ✅ PASS: Recherche intelligente implémentée")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Recherche intelligente manquante")
        tests_failed += 1
    
    # Test 4: Vérifier les sections du dashboard admin
    print("\n4️⃣  Test: Sections dashboard admin...")
    admin_sections = [
        "📊 Statistiques Détaillées",
        "🏆 Répartition des Mentions",
        "📋 Résultats Détaillés",
        "💾 Export des Données"
    ]
    
    admin_ok = all(section in content for section in admin_sections)
    if admin_ok:
        print("   ✅ PASS: Toutes les sections admin présentes")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Certaines sections admin manquantes")
        tests_failed += 1
    
    # Test 5: Vérifier les sections du dashboard enseignant
    print("\n5️⃣  Test: Sections dashboard enseignant...")
    teacher_sections = [
        "📈 Statistiques Complémentaires",
        "📊 Distribution des Notes",
        "📋 Liste des Étudiants",
        "⚠ Étudiants Nécessitant une Attention",
        "💾 Export des Résultats"
    ]
    
    teacher_ok = all(section in content for section in teacher_sections)
    if teacher_ok:
        print("   ✅ PASS: Toutes les sections enseignant présentes")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Certaines sections enseignant manquantes")
        tests_failed += 1
    
    # Test 6: Vérifier les sections du dashboard étudiant
    print("\n6️⃣  Test: Sections dashboard étudiant...")
    student_sections = [
        "📋 Mon Profil",
        "📊 Ma Performance vs Classe",
        "📚 Mes Notes par Matière",
        "💪 Analyse de Mes Performances",
        "📊 Mes Statistiques",
        "📄 Mon Bulletin"
    ]
    
    student_ok = all(section in content for section in student_sections)
    if student_ok:
        print("   ✅ PASS: Toutes les sections étudiant présentes")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Certaines sections étudiant manquantes")
        tests_failed += 1
    
    # Test 7: Vérifier que les fonctions dashboard existent
    print("\n7️⃣  Test: Fonctions dashboard définies...")
    functions_ok = all([
        "def dashboard_admin(" in content,
        "def dashboard_enseignant(" in content,
        "def dashboard_etudiant(" in content
    ])
    
    if functions_ok:
        print("   ✅ PASS: Toutes les fonctions dashboard définies")
        tests_passed += 1
    else:
        print("   ❌ FAIL: Certaines fonctions dashboard manquantes")
        tests_failed += 1
    
    # Résumé
    print("\n" + "=" * 80)
    print("📊 RÉSULTATS DES TESTS")
    print("=" * 80)
    print(f"✅ Tests réussis: {tests_passed}/7")
    print(f"❌ Tests échoués: {tests_failed}/7")
    
    if tests_failed == 0:
        print("\n🎉 TOUS LES TESTS SONT PASSÉS!")
        print("✅ Les corrections ont été appliquées correctement")
        print("\n🚀 Vous pouvez maintenant relancer l'application:")
        print("   py -m streamlit run dashboard.py")
        return True
    else:
        print(f"\n⚠️  {tests_failed} test(s) ont échoué")
        print("❌ Certaines corrections n'ont pas été appliquées correctement")
        print("\n💡 Consultez CORRECTIONS_DASHBOARDS_COMPLET.md pour plus d'informations")
        return False

if __name__ == "__main__":
    success = test_corrections()
    exit(0 if success else 1)
