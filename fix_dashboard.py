#!/usr/bin/env python3
import shutil
import sys

# Copier le fichier du backup vers la racine
backup_file = r"C:\Users\hp\projet_moodle_auto\backups\backup_20251107_191708\dashboard.py"
root_file = r"C:\Users\hp\projet_moodle_auto\dashboard.py"

try:
    shutil.copy2(backup_file, root_file)
    print(f"✅ dashboard.py remplacé avec succès depuis le backup")
    sys.exit(0)
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)
