import ast
import sys

print("="*60)
print("Vérification syntaxe main.py")
print("="*60)
try:
    with open(r'C:\Users\hp\projet_moodle_auto\src\main.py', 'r', encoding='utf-8') as f:
        code = f.read()
    ast.parse(code)
    print("✓ main.py - OK")
except SyntaxError as e:
    print(f"✗ ERREUR Syntaxe dans main.py:")
    print(f"  Ligne {e.lineno}: {e.msg}")
    print(f"  Texte: {e.text}")
    sys.exit(1)

print("\n" + "="*60)
print("Vérification syntaxe dashboard.py")
print("="*60)
try:
    with open(r'C:\Users\hp\projet_moodle_auto\dashboard.py', 'r', encoding='utf-8') as f:
        code = f.read()
    ast.parse(code)
    print("✓ dashboard.py - OK")
except SyntaxError as e:
    print(f"✗ ERREUR Syntaxe dans dashboard.py:")
    print(f"  Ligne {e.lineno}: {e.msg}")
    print(f"  Texte: {e.text}")
    sys.exit(1)

print("\n" + "="*60)
print("✓ Tous les fichiers sont valides !")
print("="*60)
