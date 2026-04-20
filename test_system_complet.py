# -*- coding: utf-8 -*-
"""
Script de test complet du système
Vérifie que tout fonctionne: base de données, génération bulletins, indicateurs
"""
import sys
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import ResultsDatabase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_complet():
    """Test complet du système"""
    print("=" * 60)
    print("🧪 TEST COMPLET DU SYSTÈME")
    print("=" * 60)
    
    # 1. Initialiser la base de données
    print("\n📦 1. Initialisation base de données...")
    db = ResultsDatabase("data/resultats.db")
    print("✅ Base de données initialisée")
    
    # 2. Vérifier les notes
    print("\n📊 2. Vérification des notes...")
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM notes_ue")
    nb_notes = cursor.fetchone()[0]
    print(f"   📝 {nb_notes} notes dans notes_ue")
    
    if nb_notes == 0:
        print("   ⚠️ Aucune note trouvée - importez des données d'abord")
        conn.close()
        return
    
    # Afficher quelques exemples
    cursor.execute("""
        SELECT 
            e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
            ue.nom as matiere,
            n.note
        FROM notes_ue n
        JOIN etudiants e ON n.etudiant_id = e.id
        JOIN unites_enseignement ue ON n.ue_id = ue.id
        LIMIT 3
    """)
    exemples = cursor.fetchall()
    print("   Exemples de notes:")
    for etudiant, matiere, note in exemples:
        print(f"      • {etudiant} - {matiere}: {note}/20")
    
    # 3. Générer les bulletins consolidés
    print("\n📄 3. Génération des bulletins consolidés...")
    result = db.generer_bulletins_consolides()
    
    bulletins_generes = result.get('bulletins_generes', 0)
    bulletins_valides = result.get('bulletins_valides', 0)
    
    print(f"   ✅ {bulletins_generes} bulletins générés")
    print(f"   ✅ {bulletins_valides} bulletins valides (avec moyennes)")
    
    if bulletins_valides == 0:
        print("   ❌ ERREUR: Aucun bulletin valide généré!")
        conn.close()
        return
    
    # 4. Vérifier les bulletins en base
    print("\n📋 4. Vérification bulletins en base...")
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
    total_bulletins = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
    bulletins_avec_moyenne = cursor.fetchone()[0]
    
    print(f"   📊 Total bulletins: {total_bulletins}")
    print(f"   ✅ Bulletins avec moyenne: {bulletins_avec_moyenne}")
    
    # Afficher quelques exemples
    cursor.execute("""
        SELECT 
            e.nom || ' ' || COALESCE(e.prenom, '') as etudiant,
            b.moyenne_generale,
            b.mention,
            b.statut
        FROM bulletins_consolides b
        JOIN etudiants e ON b.etudiant_id = e.id
        WHERE b.moyenne_generale IS NOT NULL AND b.moyenne_generale > 0
        ORDER BY b.moyenne_generale DESC
        LIMIT 5
    """)
    exemples_bulletins = cursor.fetchall()
    print("\n   Top 5 des étudiants:")
    for i, (etudiant, moyenne, mention, statut) in enumerate(exemples_bulletins, 1):
        print(f"      {i}. {etudiant}: {moyenne:.2f}/20 ({mention}) - {statut}")
    
    conn.close()
    
    # 5. Calculer les indicateurs de performance
    print("\n📈 5. Calcul des indicateurs de performance...")
    indicators = db.calculer_indicateurs_performance()
    
    if not indicators or indicators.get('nombre_etudiants', 0) == 0:
        print("   ❌ ERREUR: Indicateurs non calculés!")
        return
    
    print("\n" + "=" * 60)
    print("📊 INDICATEURS DE PERFORMANCE")
    print("=" * 60)
    print(f"👥 Nombre d'étudiants: {indicators.get('nombre_etudiants', 0)}")
    print(f"📈 Moyenne générale: {indicators.get('moyenne_generale', 0):.2f}/20")
    print(f"📊 Médiane: {indicators.get('mediane_classe', 0):.2f}/20")
    print(f"📉 Écart-type: {indicators.get('ecart_type', 0):.2f}")
    print(f"📌 Note min: {indicators.get('note_min', 0):.2f}/20")
    print(f"📌 Note max: {indicators.get('note_max', 0):.2f}/20")
    print(f"✅ Taux réussite: {indicators.get('taux_reussite', 0):.1f}%")
    print(f"⭐ Taux excellence (≥16): {indicators.get('taux_excellence', 0):.1f}%")
    print(f"🎯 Admis: {indicators.get('nb_admis', 0)}")
    print(f"❌ Ajournés: {indicators.get('nb_ajournes', 0)}")
    print("=" * 60)
    
    # 6. Vérifier la table indicateurs_performance
    print("\n📊 6. Vérification table indicateurs_performance...")
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM indicateurs_performance")
    nb_indicateurs = cursor.fetchone()[0]
    print(f"   📝 {nb_indicateurs} entrées dans indicateurs_performance")
    
    if nb_indicateurs > 0:
        cursor.execute("""
            SELECT 
                type_indicateur,
                nombre_etudiants,
                moyenne_generale,
                taux_reussite,
                date_calcul
            FROM indicateurs_performance
            ORDER BY date_calcul DESC
            LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            type_ind, nb_etu, moy, taux, date = result
            print(f"   Dernier calcul ({date}):")
            print(f"      Type: {type_ind}")
            print(f"      Étudiants: {nb_etu}")
            print(f"      Moyenne: {moy:.2f}/20")
            print(f"      Taux réussite: {taux:.1f}%")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ TEST COMPLET RÉUSSI")
    print("=" * 60)
    print("\n💡 Prochaines étapes:")
    print("   1. Lancez le dashboard: streamlit run src/main.py")
    print("   2. Connectez-vous avec vos identifiants")
    print("   3. Les indicateurs devraient s'afficher automatiquement")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_complet()
    except Exception as e:
        print(f"\n❌ ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
