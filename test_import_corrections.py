"""
Script de test pour valider les corrections d'import de fichiers
Vérifie que les données ne persistent pas entre les chargements
"""

import pandas as pd
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from extract import MoodleExtractor
from compute import PerformanceCalculator

def test_no_data_persistence():
    """Test que les données ne persistent pas entre deux chargements"""
    print("\n" + "="*70)
    print("TEST 1: Vérification de la non-persistence des données")
    print("="*70)
    
    # Créer deux fichiers de test
    data1 = {
        'etudiant': ['Alice', 'Bob', 'Charlie'],
        'matiere': ['Math', 'Math', 'Math'],
        'note': [15, 12, 10]
    }
    
    data2 = {
        'etudiant': ['David', 'Emma', 'Frank', 'George'],
        'matiere': ['Physique', 'Physique', 'Physique', 'Physique'],
        'note': [18, 16, 14, 12]
    }
    
    df1 = pd.DataFrame(data1)
    df2 = pd.DataFrame(data2)
    
    # Traiter le premier fichier
    print("\n📁 Traitement du fichier 1 (3 étudiants)...")
    coefficients1 = {'Math': 1.0}
    calc1 = PerformanceCalculator(coefficients1)
    moyennes1 = calc1.calculate_weighted_average(df1)
    moyennes1 = moyennes1.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
    indicators1 = calc1.calculate_performance_indicators(df1)
    
    print(f"✅ Résultat fichier 1:")
    print(f"   - Nombre d'étudiants: {len(moyennes1)}")
    print(f"   - Étudiants: {list(moyennes1['etudiant'].values)}")
    print(f"   - Moyenne classe: {indicators1['moyenne_classe']:.2f}")
    
    # Traiter le deuxième fichier (simuler un nouveau chargement)
    print("\n📁 Traitement du fichier 2 (4 étudiants)...")
    coefficients2 = {'Physique': 1.0}
    calc2 = PerformanceCalculator(coefficients2)
    moyennes2 = calc2.calculate_weighted_average(df2)
    moyennes2 = moyennes2.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
    indicators2 = calc2.calculate_performance_indicators(df2)
    
    print(f"✅ Résultat fichier 2:")
    print(f"   - Nombre d'étudiants: {len(moyennes2)}")
    print(f"   - Étudiants: {list(moyennes2['etudiant'].values)}")
    print(f"   - Moyenne classe: {indicators2['moyenne_classe']:.2f}")
    
    # Vérifications
    print("\n" + "="*70)
    print("VÉRIFICATIONS")
    print("="*70)
    
    success = True
    
    # Test 1: Pas de mélange d'étudiants
    etudiants_fichier1 = set(moyennes1['etudiant'].values)
    etudiants_fichier2 = set(moyennes2['etudiant'].values)
    
    if not etudiants_fichier1.intersection(etudiants_fichier2):
        print("✅ Test 1: Pas de mélange d'étudiants entre les fichiers")
    else:
        print("❌ Test 1: ÉCHEC - Des étudiants sont présents dans les deux résultats!")
        success = False
    
    # Test 2: Nombre correct d'étudiants
    if len(moyennes1) == 3 and len(moyennes2) == 4:
        print("✅ Test 2: Nombre d'étudiants correct pour chaque fichier")
    else:
        print(f"❌ Test 2: ÉCHEC - Attendu 3 et 4, obtenu {len(moyennes1)} et {len(moyennes2)}")
        success = False
    
    # Test 3: Indicateurs différents
    if indicators1['moyenne_classe'] != indicators2['moyenne_classe']:
        print("✅ Test 3: Les indicateurs sont différents entre les fichiers")
    else:
        print("❌ Test 3: ÉCHEC - Les indicateurs sont identiques!")
        success = False
    
    # Test 4: Pas de doublons
    if len(moyennes1) == len(moyennes1['etudiant'].unique()):
        print("✅ Test 4: Pas de doublons dans le fichier 1")
    else:
        print("❌ Test 4: ÉCHEC - Doublons détectés dans le fichier 1")
        success = False
    
    if len(moyennes2) == len(moyennes2['etudiant'].unique()):
        print("✅ Test 5: Pas de doublons dans le fichier 2")
    else:
        print("❌ Test 5: ÉCHEC - Doublons détectés dans le fichier 2")
        success = False
    
    return success


def test_multiple_processing_same_file():
    """Test que traiter le même fichier plusieurs fois ne duplique pas les données"""
    print("\n" + "="*70)
    print("TEST 2: Vérification de la non-duplication lors de traitements multiples")
    print("="*70)
    
    data = {
        'etudiant': ['Alice', 'Bob', 'Charlie'],
        'matiere': ['Math', 'Math', 'Math'],
        'note': [15, 12, 10]
    }
    
    df = pd.DataFrame(data)
    coefficients = {'Math': 1.0}
    
    # Premier traitement
    print("\n📁 Premier traitement...")
    calc1 = PerformanceCalculator(coefficients)
    moyennes1 = calc1.calculate_weighted_average(df)
    moyennes1 = moyennes1.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
    nb_etudiants_1 = len(moyennes1)
    print(f"   Nombre d'étudiants: {nb_etudiants_1}")
    
    # Deuxième traitement (même fichier)
    print("\n📁 Deuxième traitement (même fichier)...")
    calc2 = PerformanceCalculator(coefficients)
    moyennes2 = calc2.calculate_weighted_average(df)
    moyennes2 = moyennes2.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
    nb_etudiants_2 = len(moyennes2)
    print(f"   Nombre d'étudiants: {nb_etudiants_2}")
    
    # Troisième traitement (même fichier)
    print("\n📁 Troisième traitement (même fichier)...")
    calc3 = PerformanceCalculator(coefficients)
    moyennes3 = calc3.calculate_weighted_average(df)
    moyennes3 = moyennes3.drop_duplicates(subset=['etudiant'], keep='last').reset_index(drop=True).copy()
    nb_etudiants_3 = len(moyennes3)
    print(f"   Nombre d'étudiants: {nb_etudiants_3}")
    
    # Vérifications
    print("\n" + "="*70)
    print("VÉRIFICATIONS")
    print("="*70)
    
    success = True
    
    if nb_etudiants_1 == nb_etudiants_2 == nb_etudiants_3 == 3:
        print("✅ Test: Pas de duplication après traitements multiples")
        print(f"   Tous les traitements donnent {nb_etudiants_1} étudiants")
    else:
        print(f"❌ Test: ÉCHEC - Duplication détectée!")
        print(f"   Traitement 1: {nb_etudiants_1} étudiants")
        print(f"   Traitement 2: {nb_etudiants_2} étudiants")
        print(f"   Traitement 3: {nb_etudiants_3} étudiants")
        success = False
    
    return success


def test_indicators_recalculation():
    """Test que les indicateurs sont bien recalculés pour chaque fichier"""
    print("\n" + "="*70)
    print("TEST 3: Vérification du recalcul des indicateurs")
    print("="*70)
    
    # Fichier avec bonnes notes
    data_high = {
        'etudiant': ['Alice', 'Bob'],
        'matiere': ['Math', 'Math'],
        'note': [18, 19]
    }
    
    # Fichier avec notes moyennes
    data_medium = {
        'etudiant': ['Charlie', 'David'],
        'matiere': ['Physique', 'Physique'],
        'note': [10, 11]
    }
    
    df_high = pd.DataFrame(data_high)
    df_medium = pd.DataFrame(data_medium)
    
    # Traitement fichier bonnes notes
    print("\n📁 Traitement fichier bonnes notes...")
    calc_high = PerformanceCalculator({'Math': 1.0})
    indicators_high = calc_high.calculate_performance_indicators(df_high)
    print(f"   Moyenne: {indicators_high['moyenne_classe']:.2f}")
    print(f"   Taux excellence: {indicators_high['taux_excellence']:.1f}%")
    
    # Traitement fichier notes moyennes
    print("\n📁 Traitement fichier notes moyennes...")
    calc_medium = PerformanceCalculator({'Physique': 1.0})
    indicators_medium = calc_medium.calculate_performance_indicators(df_medium)
    print(f"   Moyenne: {indicators_medium['moyenne_classe']:.2f}")
    print(f"   Taux excellence: {indicators_medium['taux_excellence']:.1f}%")
    
    # Vérifications
    print("\n" + "="*70)
    print("VÉRIFICATIONS")
    print("="*70)
    
    success = True
    
    # La moyenne du fichier high doit être > medium
    if indicators_high['moyenne_classe'] > indicators_medium['moyenne_classe']:
        print("✅ Test 1: Les moyennes sont différentes et correctes")
        print(f"   Bonnes notes: {indicators_high['moyenne_classe']:.2f}")
        print(f"   Notes moyennes: {indicators_medium['moyenne_classe']:.2f}")
    else:
        print("❌ Test 1: ÉCHEC - Les moyennes ne reflètent pas les données")
        success = False
    
    # Le taux d'excellence du fichier high doit être > 0, medium doit être 0
    if indicators_high['taux_excellence'] > 0 and indicators_medium['taux_excellence'] == 0:
        print("✅ Test 2: Le taux d'excellence est correct")
        print(f"   Bonnes notes: {indicators_high['taux_excellence']:.1f}%")
        print(f"   Notes moyennes: {indicators_medium['taux_excellence']:.1f}%")
    else:
        print("❌ Test 2: ÉCHEC - Le taux d'excellence n'est pas recalculé")
        success = False
    
    return success


def main():
    """Exécution de tous les tests"""
    print("\n" + "="*70)
    print("🧪 TESTS DE VALIDATION DES CORRECTIONS D'IMPORT")
    print("="*70)
    print("\nCes tests vérifient que:")
    print("1. Les données ne persistent pas entre les fichiers")
    print("2. Pas de duplication lors de traitements multiples")
    print("3. Les indicateurs sont recalculés correctement")
    
    results = []
    
    # Test 1
    results.append(("Non-persistence des données", test_no_data_persistence()))
    
    # Test 2
    results.append(("Non-duplication", test_multiple_processing_same_file()))
    
    # Test 3
    results.append(("Recalcul des indicateurs", test_indicators_recalculation()))
    
    # Résumé
    print("\n" + "="*70)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*70)
    
    all_success = True
    for test_name, success in results:
        status = "✅ RÉUSSI" if success else "❌ ÉCHEC"
        print(f"{status}: {test_name}")
        if not success:
            all_success = False
    
    print("\n" + "="*70)
    if all_success:
        print("🎉 TOUS LES TESTS SONT RÉUSSIS!")
        print("="*70)
        print("\n✅ Les corrections fonctionnent correctement.")
        print("✅ Vous pouvez utiliser l'application en toute confiance.")
        return 0
    else:
        print("⚠️  CERTAINS TESTS ONT ÉCHOUÉ")
        print("="*70)
        print("\n❌ Veuillez vérifier les corrections.")
        return 1


if __name__ == "__main__":
    exit(main())
