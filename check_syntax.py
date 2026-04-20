#!/usr/bin/env python3
import sys
import py_compile

try:
    py_compile.compile(r'C:\Users\hp\projet_moodle_auto\dashboard.py', doraise=True)
    print("✅ Syntaxe du dashboard.py OK!")
except py_compile.PyCompileError as e:
    print(f"❌ Erreur de syntaxe: {e}")
    sys.exit(1)
