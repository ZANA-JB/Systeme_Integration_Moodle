# -*- coding: utf-8 -*-
"""Recherche et corrige st.query_params dans tous les fichiers Python"""
import os
from pathlib import Path

def fix_experimental_params():
    """Corrige st.experimental dans tous les fichiers .py"""
    root_dir = Path(".")
    files_fixed = []
    
    for py_file in root_dir.rglob("*.py"):
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original = content
            
            # Remplacer toutes les variantes
            content = content.replace('st.query_params', 'st.query_params')
            content = content.replace('st.query_params', 'st.query_params')
            
            if content != original:
                with open(py_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                files_fixed.append(str(py_file))
                print(f"✅ Corrigé: {py_file}")
        except Exception as e:
            print(f"⚠️ Erreur avec {py_file}: {e}")
    
    if files_fixed:
        print(f"\n✅ {len(files_fixed)} fichier(s) corrigé(s)")
    else:
        print("\n✅ Aucune correction nécessaire")
    
    return files_fixed

if __name__ == "__main__":
    print("🔍 Recherche de st.experimental_*_query_params...")
    fix_experimental_params()
