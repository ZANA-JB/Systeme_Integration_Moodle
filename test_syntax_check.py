#!/usr/bin/env python3
"""Teste l'importation du dashboard"""
import sys
import traceback

sys.path.insert(0, r'C:\Users\hp\projet_moodle_auto')

try:
    print("🔍 Vérification de la syntaxe du dashboard.py...")
    import ast
    with open(r'C:\Users\hp\projet_moodle_auto\dashboard.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    ast.parse(code)
    print("✅ Syntaxe OK - aucune erreur d'indentation ou de syntaxe détectée!")
    
except SyntaxError as e:
    print(f"❌ Erreur de syntaxe: {e}")
    print(f"   Ligne {e.lineno}: {e.text}")
    traceback.print_exc()
    sys.exit(1)
except Exception as e:
    print(f"❌ Erreur: {e}")
    traceback.print_exc()
    sys.exit(1)
