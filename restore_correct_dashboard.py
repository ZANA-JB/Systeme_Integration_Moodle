#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Restaure le bon dashboard depuis le backup"""
import shutil
from pathlib import Path

src = Path("C:/Users/hp/projet_moodle_auto/backups/backup_20251107_191708/dashboard.py")
dst = Path("C:/Users/hp/projet_moodle_auto/dashboard.py")

# Sauvegarder l'actuel en backup
if dst.exists():
    backup = Path("C:/Users/hp/projet_moodle_auto/dashboard_mixed_backup.py")
    shutil.copy2(dst, backup)
    print(f"✅ Ancienne version sauvegardée: {backup}")

# Copier la bonne version depuis le backup
shutil.copy2(src, dst)
print(f"✅ Bon dashboard restauré: {dst}")
print("\n🎉 Le bon dashboard du backup a été restauré!")
print("\nVous pouvez maintenant relancer:")
print("   streamlit run dashboard.py")
