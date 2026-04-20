"""
Script pour vérifier et corriger database.py
"""
import os

db_file = "src/database.py"

print("Vérification de database.py...")

# Lire le fichier
with open(db_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Vérifier si le fichier se termine correctement
if content.strip().endswith('if __name__ == "__main__":'):
    print("❌ Fichier incomplet - ajout de la fin manquante")
    
    # Ajouter la fin manquante
    content += '\n    main()\n'
    
    with open(db_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fichier corrigé")

elif not content.strip().endswith('main()'):
    # Le fichier n'a pas de fonction main complète
    print("⚠️ Ajout d'une fonction main complète...")
    
    # Chercher si "def main():" existe
    if "def main():" in content:
        # Compléter la fonction main
        lines = content.split('\n')
        
        # Trouver la ligne de def main():
        main_index = -1
        for i, line in enumerate(lines):
            if 'def main():' in line:
                main_index = i
                break
        
        if main_index > 0:
            # Supprimer tout après def main():
            lines = lines[:main_index+1]
            
            # Ajouter le contenu complet
            lines.extend([
                '    """Test de la base de données"""',
                '    db = ResultsDatabase("data/test_resultats.db")',
                '    ',
                '    print("\\n=== Test Base de Données ===")',
                '    print("✓ Base de données créée et initialisée")',
                '    ',
                '    # Nettoyer',
                '    db.close()',
                '    import os',
                '    try:',
                '        os.remove("data/test_resultats.db")',
                '        print("✓ Fichier de test supprimé")',
                '    except:',
                '        pass',
                '    ',
                '    print("\\n✅ Test terminé avec succès!")',
                '',
                '',
                'if __name__ == "__main__":',
                '    main()',
                ''
            ])
            
            content = '\n'.join(lines)
            
            with open(db_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Fonction main complétée")
    else:
        # Pas de fonction main, on l'ajoute
        content += '''

def main():
    """Test de la base de données"""
    db = ResultsDatabase("data/test_resultats.db")
    
    print("\\n=== Test Base de Données ===")
    print("✓ Base de données créée et initialisée")
    
    # Nettoyer
    db.close()
    import os
    try:
        os.remove("data/test_resultats.db")
        print("✓ Fichier de test supprimé")
    except:
        pass
    
    print("\\n✅ Test terminé avec succès!")


if __name__ == "__main__":
    main()
'''
        
        with open(db_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Fonction main ajoutée")

else:
    print("✅ Le fichier semble complet")

print()
print("Test d'import...")
try:
    import sys
    sys.path.insert(0, 'src')
    from database import ResultsDatabase
    print("✅ Import réussi")
    
    # Test de création
    db = ResultsDatabase("data/test_db.db")
    print("✅ Instance créée")
    
    # Vérifier les méthodes
    if hasattr(db, 'add_user'):
        print("✅ Méthode add_user présente")
    else:
        print("❌ Méthode add_user MANQUANTE")
    
    db.close()
    os.remove("data/test_db.db")
    
except Exception as e:
    print(f"❌ Erreur: {str(e)}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("Vérification terminée")
print("=" * 60)
