# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'src')

from database import ResultsDatabase
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

print("="*60)
print("TEST ET CORRECTION - BULLETINS ET INDICATEURS")
print("="*60)

# Initialiser la base
db = ResultsDatabase("data/resultats.db")

# Supprimer les bulletins existants pour forcer une régénération propre
conn = db.get_connection()
cursor = conn.cursor()
print("\n🗑️ Suppression des bulletins existants...")
cursor.execute("DELETE FROM bulletins_consolides")
conn.commit()
conn.close()
print("✅ Bulletins supprimés")

# Vérifier les notes
conn = db.get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM notes_ue")
nb_notes = cursor.fetchone()[0]
print(f"\n📊 Nombre de notes dans notes_ue: {nb_notes}")

if nb_notes > 0:
    cursor.execute("SELECT COUNT(DISTINCT etudiant_id) FROM notes_ue")
    nb_etudiants = cursor.fetchone()[0]
    print(f"👥 Nombre d'étudiants avec notes: {nb_etudiants}")
    
    # Exemples de notes
    cursor.execute("""
        SELECT e.nom, ue.nom, n.note 
        FROM notes_ue n
        JOIN etudiants e ON n.etudiant_id = e.id
        JOIN unites_enseignement ue ON n.ue_id = ue.id
        LIMIT 3
    """)
    exemples = cursor.fetchall()
    print("\n📝 Exemples de notes:")
    for ex in exemples:
        print(f"   - {ex[0]} | {ex[1]} | {ex[2]}/20")

conn.close()

# Forcer la génération des bulletins
print("\n" + "="*60)
print("🔄 GÉNÉRATION DES BULLETINS")
print("="*60)

result = db.generer_bulletins_consolides()
print(f"\n✅ Résultat: {result}")

# Vérifier les bulletins générés
conn = db.get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM bulletins_consolides")
total = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM bulletins_consolides WHERE moyenne_generale IS NOT NULL AND moyenne_generale > 0")
valides = cursor.fetchone()[0]

print(f"\n📊 Bulletins en base: {total} total, {valides} valides")

if valides > 0:
    cursor.execute("""
        SELECT e.nom, b.moyenne_generale, b.mention, b.statut
        FROM bulletins_consolides b
        JOIN etudiants e ON b.etudiant_id = e.id
        WHERE b.moyenne_generale > 0
        ORDER BY b.moyenne_generale DESC
        LIMIT 5
    """)
    top5 = cursor.fetchall()
    print("\n🏆 Top 5 étudiants:")
    for i, student in enumerate(top5, 1):
        print(f"   {i}. {student[0]}: {student[1]:.2f}/20 - {student[2]} ({student[3]})")

conn.close()

# Tester le calcul des indicateurs
print("\n" + "="*60)
print("📊 CALCUL DES INDICATEURS")
print("="*60)

indicators = db.calculer_indicateurs_performance()

if indicators and indicators.get('nombre_etudiants', 0) > 0:
    print(f"\n✅ INDICATEURS CALCULÉS AVEC SUCCÈS!")
    print(f"   👥 Étudiants: {indicators['nombre_etudiants']}")
    print(f"   📈 Moyenne classe: {indicators['moyenne_classe']:.2f}/20")
    print(f"   📊 Min: {indicators['note_min']:.2f} | Max: {indicators['note_max']:.2f}")
    print(f"   ✅ Taux réussite: {indicators['taux_reussite']:.1f}%")
    print(f"   🌟 Taux excellence: {indicators['taux_excellence']:.1f}%")
    print(f"   📉 Écart-type: {indicators['ecart_type']:.2f}")
else:
    print(f"\n❌ ÉCHEC DU CALCUL DES INDICATEURS")
    print(f"   Résultat: {indicators}")

print("\n" + "="*60)
print("FIN DU TEST")
print("="*60)
