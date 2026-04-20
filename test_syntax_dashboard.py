#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test de syntaxe pour dashboard.py"""

import sys
import py_compile

try:
    print("Test de syntaxe pour dashboard.py...")
    py_compile.compile('dashboard.py', doraise=True)
    print("✅ dashboard.py: Syntaxe OK")
except SyntaxError as e:
    print(f"❌ Erreur de syntaxe dans dashboard.py:")
    print(f"   Ligne {e.lineno}: {e.msg}")
    print(f"   {e.text}")
    sys.exit(1)

try:
    print("\nTest de syntaxe pour src/main.py...")
    py_compile.compile('src/main.py', doraise=True)
    print("✅ src/main.py: Syntaxe OK")
except SyntaxError as e:
    print(f"❌ Erreur de syntaxe dans src/main.py:")
    print(f"   Ligne {e.lineno}: {e.msg}")
    print(f"   {e.text}")
    sys.exit(1)

print("\n✅ Tous les fichiers ont une syntaxe correcte!")
