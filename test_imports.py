"""Test d'import pour trouver les erreurs"""
import sys

print("Test 1: Import de main.py")
print("-" * 60)
try:
    sys.path.insert(0, r'C:\Users\hp\projet_moodle_auto\src')
    import main
    print("✓ main.py importé avec succès")
except Exception as e:
    print(f"✗ Erreur lors de l'import de main.py:")
    print(f"  Type: {type(e).__name__}")
    print(f"  Message: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n\nTest 2: Import de dashboard.py")
print("-" * 60)
try:
    sys.path.insert(0, r'C:\Users\hp\projet_moodle_auto')
    import dashboard
    print("✓ dashboard.py importé avec succès")
except Exception as e:
    print(f"✗ Erreur lors de l'import de dashboard.py:")
    print(f"  Type: {type(e).__name__}")
    print(f"  Message: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n\nFIN DES TESTS")
