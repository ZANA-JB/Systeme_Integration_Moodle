#!/usr/bin/env python3
"""Restaure le dashboard depuis le backup"""
import shutil
import sys

backup = r"C:\Users\hp\projet_moodle_auto\backups\backup_20251107_191708\dashboard.py"
root = r"C:\Users\hp\projet_moodle_auto\dashboard.py"

try:
    # Lire le contenu du backup
    with open(backup, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # S'assurer que logging est importé au début
    if 'import logging' not in content[:500]:
        # Trouver la ligne après les imports
        lines = content.split('\n')
        insert_idx = 0
        for i, line in enumerate(lines[:20]):
            if 'from io import BytesIO' in line:
                insert_idx = i + 1
                break
        
        # Ajouter logging
        lines.insert(insert_idx, 'import logging')
        lines.insert(insert_idx + 1, '')
        lines.insert(insert_idx + 2, '# Configuration du logging')
        lines.insert(insert_idx + 3, 'logging.basicConfig(level=logging.INFO)')
        lines.insert(insert_idx + 4, 'logger = logging.getLogger(__name__)')
        content = '\n'.join(lines)
    
    # Écrire à la racine
    with open(root, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Dashboard restauré depuis le backup avec logging configuré!")
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)
