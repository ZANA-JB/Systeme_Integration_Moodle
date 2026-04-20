"""
Test de génération de PDF avec encodage UTF-8
"""
import sys
import os

# Ajouter le répertoire src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from report import BulletinGenerator
import pandas as pd

print("\n=== Test de Génération de PDF avec UTF-8 ===\n")

# Données de test avec caractères accentués
notes_data = {
    'etudiant': ['Amélie Dupré'] * 4,
    'matiere': ['Mathématiques', 'Français', 'Géographie', 'Économie'],
    'note': [15.5, 13.0, 17.0, 14.5],
    'coefficient': [3, 2, 3, 2]
}
df_notes = pd.DataFrame(notes_data)

moyennes_data = {
    'etudiant': ['Amélie Dupré'],
    'moyenne_generale': [15.20],
    'mention': ['Bien'],
    'statut': ['Admis'],
    'rang': [1]
}
df_moyennes = pd.DataFrame(moyennes_data)

indicators = {
    'nombre_etudiants': 50,
    'moyenne_classe': 13.5,
    'mediane_classe': 13.2,
    'ecart_type': 2.3,
    'note_min': 8.5,
    'note_max': 18.2,
    'taux_reussite': 85.0,
    'taux_excellence': 12.0
}

print("Génération du bulletin avec caractères accentués...")

try:
    generator = BulletinGenerator(output_dir="test_output")
    
    filename = generator.generate_bulletin(
        etudiant='Amélie Dupré',
        notes_detail=df_notes,
        moyenne_generale=15.20,
        mention='Bien',
        statut='Admis',
        rang=1,
        indicators=indicators
    )
    
    print(f"\n✅ Bulletin généré avec succès!")
    print(f"📁 Fichier: {filename}")
    print(f"📊 Taille: {os.path.getsize(filename)} octets")
    print("\n⚠️ Note: Si vous voyez des caractères étranges dans le PDF,")
    print("   installez les polices DejaVu: pip install reportlab")
    
except Exception as e:
    print(f"\n❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*50)
