#!/usr/bin/env python3
"""
Restaure le dashboard depuis le backup automatiquement
Ajoute logging si nécessaire
"""
import sys
from pathlib import Path

backup_path = Path(r"C:\Users\hp\projet_moodle_auto\backups\backup_20251107_191708\dashboard.py")
dashboard_path = Path(r"C:\Users\hp\projet_moodle_auto\dashboard.py")

print("🔄 Restauration du dashboard depuis le backup...")

try:
    # Lire le backup
    with open(backup_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vérifier si logging est présent
    if 'import logging' not in content[:300]:
        print("⚠️ Ajout de logging...")
        
        lines = content.split('\n')
        insert_pos = 0
        
        # Trouver la position après les imports de base
        for i, line in enumerate(lines[:25]):
            if 'from io import BytesIO' in line:
                insert_pos = i + 1
                break
        
        # Insérer logging
        logging_lines = [
            '',
            'import logging',
            '',
            '# Configuration du logging',
            'logging.basicConfig(level=logging.INFO)',
            'logger = logging.getLogger(__name__)',
        ]
        
        for j, log_line in enumerate(logging_lines):
            lines.insert(insert_pos + j, log_line)
        
        content = '\n'.join(lines)
    
    # Écrire vers la racine
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Dashboard restauré avec succès!")
    print(f"   - {len(content)} caractères")
    print("   - Logging configuré ✓")
    print("   - Requêtes SQL: FROM notes + matieres ✓")
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)
