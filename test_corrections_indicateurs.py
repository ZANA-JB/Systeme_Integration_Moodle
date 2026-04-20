# -*- coding: utf-8 -*-
"""
Script de test pour vérifier les corrections des indicateurs
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import ResultsDatabase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_indicateurs():
    """Test des corrections des indicateurs"""
    print("\n" + "="*80)
    print("TEST DES CORRECTIONS DES INDICATEURS")
    print("="*80 + "\n")
    
    # Initialiser la base de données
    db = ResultsDatabase("data/resultats.db")
    
    print("📊 Test 1: Vérification du nombre unique d'étudiants")
    print("-" * 60)
    
    # Obtenir une connexion
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Compter le nombre d'étudiants UNIQUES dans bulletins_consolides
    cursor.execute("""
        SELECT COUNT(DISTINCT etudiant_id) 
        FROM bulletins_consolides 
        WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0
    """)
    nb_etudiants_uniques = cursor.fetchone()[0]
    print(f"   ✓ Nombre d'étudiants UNIQUES dans bulletins_consolides: {nb_etudiants_uniques}")
    
    # Compter le nombre total de lignes
    cursor.execute("""
        SELECT COUNT(*) 
        FROM bulletins_consolides 
        WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0
    """)
    nb_lignes_totales = cursor.fetchone()[0]
    print(f"   ℹ Nombre TOTAL de lignes: {nb_lignes_totales}")
    
    if nb_lignes_totales > nb_etudiants_uniques:
        print(f"   ⚠ ATTENTION: Il y a des doublons ({nb_lignes_totales - nb_etudiants_uniques} lignes en trop)")
    else:
        print(f"   ✅ Pas de doublons détectés")
    
    conn.close()
    
    print("\n📊 Test 2: Calcul des indicateurs")
    print("-" * 60)
    
    # Calculer les indicateurs
    indicators = db.calculer_indicateurs_performance()
    
    if indicators:
        print(f"   ✓ Nombre d'étudiants: {indicators.get('nombre_etudiants', 0)}")
        print(f"   ✓ Moyenne classe: {indicators.get('moyenne_classe', 0):.2f}/20")
        print(f"   ✓ Taux réussite: {indicators.get('taux_reussite', 0):.1f}%")
        print(f"   ✓ Taux excellence: {indicators.get('taux_excellence', 0):.1f}%")
        print(f"   ✓ Étudiants en difficulté (ajournés): {indicators.get('nb_ajournes', 0)}")
        print(f"   ✓ Étudiants admis: {indicators.get('nb_admis', 0)}")
        
        # Vérification de cohérence
        total = indicators.get('nb_admis', 0) + indicators.get('nb_ajournes', 0)
        if total == indicators.get('nombre_etudiants', 0):
            print(f"\n   ✅ COHÉRENCE OK: {indicators.get('nb_admis', 0)} admis + {indicators.get('nb_ajournes', 0)} ajournés = {total} étudiants")
        else:
            print(f"\n   ❌ INCOHÉRENCE: {indicators.get('nb_admis', 0)} + {indicators.get('nb_ajournes', 0)} = {total} ≠ {indicators.get('nombre_etudiants', 0)}")
    else:
        print("   ❌ Aucun indicateur calculé")
    
    print("\n📊 Test 3: Rafraîchissement des indicateurs (simulation)")
    print("-" * 60)
    print("   Calcul 1...")
    indicators1 = db.calculer_indicateurs_performance()
    nb1 = indicators1.get('nombre_etudiants', 0) if indicators1 else 0
    
    print("   Calcul 2...")
    indicators2 = db.calculer_indicateurs_performance()
    nb2 = indicators2.get('nombre_etudiants', 0) if indicators2 else 0
    
    print("   Calcul 3...")
    indicators3 = db.calculer_indicateurs_performance()
    nb3 = indicators3.get('nombre_etudiants', 0) if indicators3 else 0
    
    print(f"\n   Résultats:")
    print(f"   - Calcul 1: {nb1} étudiants")
    print(f"   - Calcul 2: {nb2} étudiants")
    print(f"   - Calcul 3: {nb3} étudiants")
    
    if nb1 == nb2 == nb3:
        print(f"\n   ✅ STABLE: Le nombre d'étudiants reste constant à {nb1}")
    else:
        print(f"\n   ❌ INSTABLE: Le nombre varie entre les calculs!")
    
    print("\n" + "="*80)
    print("FIN DES TESTS")
    print("="*80 + "\n")
    
    # Résumé final
    if nb1 == nb2 == nb3 and nb1 == nb_etudiants_uniques:
        print("✅ TOUS LES TESTS RÉUSSIS!")
        print(f"   Le nombre d'étudiants est cohérent et stable: {nb1}")
        return True
    else:
        print("⚠ PROBLÈMES DÉTECTÉS:")
        if nb1 != nb2 or nb2 != nb3:
            print("   - Le nombre d'étudiants n'est pas stable")
        if nb1 != nb_etudiants_uniques:
            print(f"   - Incohérence: calculé={nb1}, attendu={nb_etudiants_uniques}")
        return False

if __name__ == "__main__":
    try:
        success = test_indicateurs()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
