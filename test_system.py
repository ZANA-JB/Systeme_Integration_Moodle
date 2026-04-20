#!/usr/bin/env python3
"""Vérifie et lance le test du système"""
import sys
import ast

print("=" * 70)
print("🔍 VÉRIFICATION DE TOUS LES FICHIERS PYTHON")
print("=" * 70)

files_to_check = [
    r"C:\Users\hp\projet_moodle_auto\src\database.py",
    r"C:\Users\hp\projet_moodle_auto\dashboard.py",
    r"C:\Users\hp\projet_moodle_auto\src\main.py",
]

all_ok = True

for filepath in files_to_check:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        ast.parse(code)
        filename = filepath.split('\\')[-1]
        print(f"✅ {filename:20} - Syntaxe OK")
        
    except SyntaxError as e:
        filename = filepath.split('\\')[-1]
        print(f"❌ {filename:20} - Erreur ligne {e.lineno}")
        print(f"   Erreur: {e.msg}")
        print(f"   {e.text}")
        all_ok = False
    except Exception as e:
        print(f"❌ Erreur lecture: {e}")
        all_ok = False

print("=" * 70)

if all_ok:
    print("✅ TOUS LES FICHIERS SONT OK!")
    print("\n🚀 Lancement de l'application...")
    print("=" * 70)
    
    import subprocess
    import os
    
    os.chdir(r"C:\Users\hp\projet_moodle_auto")
    result = subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"])
    sys.exit(result.returncode)
else:
    print("❌ Des erreurs ont été trouvées. Corrigez-les avant de lancer.")
    sys.exit(1)
