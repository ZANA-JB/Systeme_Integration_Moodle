#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de démarrage du système avec vérification préalable
"""
import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Vérifie que les dépendances sont installées"""
    print("🔍 Vérification des dépendances...")
    required = ['streamlit', 'pandas', 'plotly', 'requests']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
            print(f"  ✅ {pkg}")
        except ImportError:
            print(f"  ❌ {pkg} MANQUANT")
            missing.append(pkg)
    
    if missing:
        print(f"\n⚠️ Installation des packages manquants...")
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)
    
    return True

def run_dashboard():
    """Lance le dashboard Streamlit"""
    print("\n" + "=" * 80)
    print("🚀 DÉMARRAGE DU SYSTÈME")
    print("=" * 80)
    print("\n✅ Tous les vérifications sont passées!")
    print("\nLe dashboard va se lancer à: http://localhost:8501")
    print("\nComptes de test:")
    print("  Admin: admin / admin123")
    print("\nAppuyez sur Ctrl+C pour arrêter le serveur.")
    print("\n" + "=" * 80)
    
    # Lancer le dashboard
    os.system('streamlit run dashboard.py')

if __name__ == "__main__":
    try:
        check_requirements()
        run_dashboard()
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        sys.exit(1)
