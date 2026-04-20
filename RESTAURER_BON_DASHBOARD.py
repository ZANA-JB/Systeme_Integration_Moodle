#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🎯 RESTAURE LE BON DASHBOARD DEPUIS LE BACKUP

Cet script:
1. Sauvegarde l'actuel (mélangé) dans dashboard_old_backup.py
2. Copie le bon depuis backup_20251107_191708/dashboard.py
3. Affiche les statistiques
"""
import shutil
from pathlib import Path

print("=" * 80)
print("🔄 RESTAURATION DU BON DASHBOARD")
print("=" * 80)

# Chemins
project_root = Path(__file__).parent
backup_source = project_root / "backups" / "backup_20251107_191708" / "dashboard.py"
current_dashboard = project_root / "dashboard.py"
backup_mixed = project_root / "dashboard_old_backup.py"

# Vérifier que les fichiers existent
if not backup_source.exists():
    print(f"❌ ERREUR: Le bon dashboard du backup n'existe pas!")
    print(f"   Chemin: {backup_source}")
    exit(1)

print(f"\n📊 ANALYSE:")
print(f"   Bon dashboard (backup):     {backup_source.stat().st_size / 1024:.1f} KB")
print(f"   Dashboard actuel (mélangé): {current_dashboard.stat().st_size / 1024:.1f} KB")

# Étape 1: Sauvegarder l'actuel
if current_dashboard.exists():
    shutil.copy2(current_dashboard, backup_mixed)
    print(f"\n✅ Ancien dashboard (mélangé) sauvegardé:")
    print(f"   → {backup_mixed}")

# Étape 2: Copier le bon depuis le backup
shutil.copy2(backup_source, current_dashboard)
print(f"\n✅ Bon dashboard restauré:")
print(f"   → {current_dashboard}")
print(f"   Taille: {current_dashboard.stat().st_size / 1024:.1f} KB")

print("\n" + "=" * 80)
print("✅ RESTAURATION COMPLÈTE!")
print("=" * 80)
print("\n🚀 Prochaines étapes:")
print("   1. Lancer le dashboard:")
print("      streamlit run dashboard.py")
print("\n   2. Se connecter avec admin/admin123")
print("\n   3. Utiliser le bon dashboard avec logo 2IE")
print("\n" + "=" * 80)
