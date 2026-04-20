#!/usr/bin/env python3
"""
Compare et restaure le dashboard
Montre les différences et restaure la version correcte
"""
import sys
from pathlib import Path

# Chemins
backup_file = Path(r"C:\Users\hp\projet_moodle_auto\backups\backup_20251107_191708\dashboard.py")
root_file = Path(r"C:\Users\hp\projet_moodle_auto\dashboard.py")

print("=" * 60)
print("📊 ANALYSE DU DASHBOARD")
print("=" * 60)

# Lire les deux fichiers
try:
    with open(backup_file, 'r', encoding='utf-8') as f:
        backup_content = f.read()
    print(f"✅ Backup chargé ({len(backup_content)} caractères)")
    
    with open(root_file, 'r', encoding='utf-8') as f:
        root_content = f.read()
    print(f"✅ Dashboard actuel chargé ({len(root_content)} caractères)")
except Exception as e:
    print(f"❌ Erreur lecture: {e}")
    sys.exit(1)

# Vérifier les éléments clés
checks = {
    'FROM notes n': ('Requête SQL correcte (FROM notes)', 'FROM notes' in backup_content),
    'JOIN matieres m': ('Join avec matieres correct', 'JOIN matieres m' in backup_content),
    'logging.getLogger': ('Logger configuré', 'logging.getLogger' in backup_content),
    'def dashboard_admin': ('Fonction dashboard_admin', 'def dashboard_admin' in backup_content),
    'def main': ('Fonction main', 'def main' in backup_content),
}

print("\n📋 VÉRIFICATIONS:")
print("-" * 60)
for check_name, (desc, result) in checks.items():
    status = "✅" if result else "❌"
    print(f"{status} {desc}")

# Recommandation
print("\n" + "=" * 60)
if 'FROM notes' in backup_content and 'FROM notes' in root_content:
    print("✅ Dashboard actuel semble bon!")
elif 'FROM notes' in backup_content and 'FROM notes' not in root_content:
    print("⚠️ ATTENTION: Le dashboard actuel utilise une structure différente")
    print("\n🔄 ACTION: Restaurer depuis le backup?")
    response = input("\nEntrez 'oui' pour restaurer: ").strip().lower()
    
    if response == 'oui':
        try:
            # Assurer que logging est présent
            if 'import logging' not in backup_content[:500]:
                # Ajouter logging après BytesIO
                lines = backup_content.split('\n')
                for i, line in enumerate(lines[:20]):
                    if 'from io import BytesIO' in line:
                        lines.insert(i+1, '')
                        lines.insert(i+2, 'import logging')
                        lines.insert(i+3, '')
                        lines.insert(i+4, '# Configuration du logging')
                        lines.insert(i+5, 'logging.basicConfig(level=logging.INFO)')
                        lines.insert(i+6, 'logger = logging.getLogger(__name__)')
                        backup_content = '\n'.join(lines)
                        break
            
            with open(root_file, 'w', encoding='utf-8') as f:
                f.write(backup_content)
            print("\n✅ Dashboard restauré avec succès!")
            print("🚀 Relancez l'application")
        except Exception as e:
            print(f"\n❌ Erreur restauration: {e}")
            sys.exit(1)
else:
    print("✅ Dashboard semble correct!")

print("=" * 60)
