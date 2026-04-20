"""Test de syntaxe rapide pour les fichiers corrigés"""
import sys
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    print("Test d'import de compute.py...")
    from compute import PerformanceCalculator
    print("✓ compute.py importé avec succès")
    
    print("\nTest d'import de dashboard.py...")
    # Ne pas importer dashboard car il utilise streamlit
    with open('dashboard.py', 'r', encoding='utf-8') as f:
        content = f.read()
    compile(content, 'dashboard.py', 'exec')
    print("✓ dashboard.py compilé avec succès")
    
    print("\nTest d'import de main.py...")
    # Vérifier la syntaxe de main.py
    with open('src/main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    compile(content, 'src/main.py', 'exec')
    print("✓ main.py compilé avec succès")
    
    print("\n" + "="*50)
    print("✅ Tous les tests de syntaxe sont passés !")
    print("="*50)
    
except SyntaxError as e:
    print(f"\n❌ Erreur de syntaxe: {e}")
    print(f"Fichier: {e.filename}")
    print(f"Ligne: {e.lineno}")
    print(f"Texte: {e.text}")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
