# -*- coding: utf-8 -*-
"""
Script pour corriger tous les problemes d'encodage
"""
import os
import sys

def fix_file_encoding(filepath):
    """Corrige l'encodage d'un fichier Python"""
    try:
        # Lire le contenu en mode binaire
        with open(filepath, 'rb') as f:
            content = f.read()
        
        # Essayer de decoder avec utf-8
        try:
            text = content.decode('utf-8')
        except UnicodeDecodeError:
            # Si echec, essayer avec cp1252 (Windows)
            text = content.decode('cp1252', errors='ignore')
        
        # Ajouter l'encodage UTF-8 en premiere ligne si absent
        lines = text.split('\n')
        if not any('coding' in line for line in lines[:3]):
            lines.insert(0, '# -*- coding: utf-8 -*-')
            text = '\n'.join(lines)
        
        # Reecrire le fichier en UTF-8
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"[OK] {filepath}")
        return True
        
    except Exception as e:
        print(f"[ERREUR] {filepath}: {str(e)}")
        return False

def main():
    print("="*70)
    print(" " * 20 + "CORRECTION DES ENCODAGES")
    print("="*70)
    print()
    
    # Fichiers a corriger
    files_to_fix = [
        'diagnostic_indicateurs.py',
        'test_bulletins_fix.py',
        'dashboard.py',
        'src/database.py',
        'src/main.py',
        'src/auth.py'
    ]
    
    success_count = 0
    for filepath in files_to_fix:
        if os.path.exists(filepath):
            if fix_file_encoding(filepath):
                success_count += 1
        else:
            print(f"[SKIP] {filepath} - fichier non trouve")
    
    print()
    print("="*70)
    print(f"Correction terminee: {success_count}/{len(files_to_fix)} fichiers corriges")
    print("="*70)

if __name__ == "__main__":
    main()
