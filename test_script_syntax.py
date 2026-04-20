"""Test rapide du script apply_dashboard_fixes.py"""
import sys

print("=" * 70)
print("🧪 TEST DE SYNTAXE - apply_dashboard_fixes.py")
print("=" * 70)
print()

try:
    # Tester la syntaxe
    print("1. Test de la syntaxe Python...")
    with open('apply_dashboard_fixes.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    compile(code, 'apply_dashboard_fixes.py', 'exec')
    print("   ✅ Syntaxe correcte!")
    
except SyntaxError as e:
    print(f"   ❌ Erreur de syntaxe à la ligne {e.lineno}")
    print(f"   Message: {e.msg}")
    if e.text:
        print(f"   Code: {e.text.strip()}")
    sys.exit(1)

except Exception as e:
    print(f"   ❌ Erreur: {e}")
    sys.exit(1)

print()
print("=" * 70)
print("✅ SCRIPT CORRECT - PRÊT À EXÉCUTER")
print("=" * 70)
print()
print("Étapes suivantes:")
print("  1. python apply_dashboard_fixes.py")
print("  2. Modifier dashboard.py (voir INSTRUCTIONS_CORRECTIONS_DASHBOARD.md)")
print("  3. streamlit run dashboard.py")
print()
