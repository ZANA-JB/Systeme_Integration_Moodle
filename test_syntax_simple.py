"""Test syntaxe rapide"""
print("Test de syntaxe...")
try:
    with open('apply_dashboard_fixes.py', 'r', encoding='utf-8') as f:
        code = f.read()
    compile(code, 'apply_dashboard_fixes.py', 'exec')
    print("✅ SYNTAXE CORRECTE!")
    print("\nVous pouvez executer:")
    print("  python apply_dashboard_fixes.py")
except SyntaxError as e:
    print(f"❌ Erreur ligne {e.lineno}: {e.msg}")
except Exception as e:
    print(f"❌ Erreur: {e}")
