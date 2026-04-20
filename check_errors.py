"""Script pour identifier les erreurs de syntaxe"""
import py_compile
import sys

files_to_check = [
    r'C:\Users\hp\projet_moodle_auto\src\main.py',
    r'C:\Users\hp\projet_moodle_auto\dashboard.py'
]

for filepath in files_to_check:
    print(f"\n{'='*60}")
    print(f"Vérification de: {filepath}")
    print('='*60)
    try:
        py_compile.compile(filepath, doraise=True)
        print(f"✓ {filepath} - OK")
    except py_compile.PyCompileError as e:
        print(f"✗ ERREUR dans {filepath}:")
        print(f"  Ligne: {e.exc_value.lineno if hasattr(e.exc_value, 'lineno') else 'N/A'}")
        print(f"  Message: {e.exc_value}")
        print(f"\n{e}")
