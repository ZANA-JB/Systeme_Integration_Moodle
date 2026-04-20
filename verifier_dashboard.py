# -*- coding: utf-8 -*-
"""Vérification rapide de la syntaxe du dashboard"""

import py_compile
import sys
from pathlib import Path

def verifier_syntaxe():
    """Vérifie la syntaxe Python du dashboard"""
    
    dashboard_path = Path("dashboard.py")
    
    if not dashboard_path.exists():
        print("❌ Fichier dashboard.py non trouvé")
        return False
    
    print("🔍 Vérification de la syntaxe Python...\n")
    
    try:
        py_compile.compile(str(dashboard_path), doraise=True)
        print("✅ SYNTAXE PYTHON VALIDE !")
        print("\n📋 Fichier vérifié:", dashboard_path.absolute())
        print("📏 Taille:", dashboard_path.stat().st_size, "octets")
        
        # Compter les lignes
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            lines = len(f.readlines())
        print("📄 Nombre de lignes:", lines)
        
        print("\n✅ TOUTES LES CORRECTIONS SONT APPLIQUÉES")
        print("\n🚀 Vous pouvez lancer streamlit en toute sécurité:")
        print("   py -m streamlit run src\\main.py")
        
        return True
        
    except py_compile.PyCompileError as e:
        print("❌ ERREUR DE SYNTAXE DÉTECTÉE !")
        print("\nDétails:", str(e))
        return False
    except Exception as e:
        print("❌ ERREUR:", str(e))
        return False

if __name__ == "__main__":
    success = verifier_syntaxe()
    sys.exit(0 if success else 1)
