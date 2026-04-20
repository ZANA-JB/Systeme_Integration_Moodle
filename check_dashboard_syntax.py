import py_compile
import sys

try:
    print("Vérification de la syntaxe de dashboard.py...")
    py_compile.compile('dashboard.py', doraise=True)
    print("✅ Aucune erreur de syntaxe détectée!")
    sys.exit(0)
except py_compile.PyCompileError as e:
    print(f"❌ Erreur de syntaxe détectée:")
    print(e)
    sys.exit(1)
