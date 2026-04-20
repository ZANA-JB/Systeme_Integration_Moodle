#!/usr/bin/env python3
import sys
import ast

try:
    with open(r"C:\Users\hp\projet_moodle_auto\src\database.py", 'r', encoding='utf-8') as f:
        ast.parse(f.read())
    print("✅ database.py syntaxe OK")
except SyntaxError as e:
    print(f"❌ Erreur ligne {e.lineno}: {e.msg}")
    sys.exit(1)

# Lance le système
import os
os.chdir(r"C:\Users\hp\projet_moodle_auto")
os.system("py -m streamlit run main.py")
