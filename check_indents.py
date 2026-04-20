"""Vérifie les tabulations vs espaces dans les fichiers"""

def check_indentation(filepath, line_num):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    if line_num > len(lines):
        print(f"Ligne {line_num} n'existe pas (fichier a {len(lines)} lignes)")
        return
    
    # Vérifier les lignes autour
    start = max(0, line_num - 5)
    end = min(len(lines), line_num + 5)
    
    print(f"\nLignes {start+1} à {end} de {filepath}:")
    print("=" * 70)
    
    for i in range(start, end):
        line = lines[i]
        # Compter tabs et espaces au début
        tabs = len(line) - len(line.lstrip('\t'))
        spaces = len(line.lstrip('\t')) - len(line.lstrip())
        
        marker = ">>>" if i == line_num - 1 else "   "
        
        print(f"{marker} Ligne {i+1:4d} [T:{tabs} S:{spaces:2d}]: {repr(line[:60])}")

print("=" * 70)
print("Vérification des indentations")
print("=" * 70)

print("\n1. main.py ligne 114:")
check_indentation(r'C:\Users\hp\projet_moodle_auto\src\main.py', 114)

print("\n2. main.py ligne 283:")
check_indentation(r'C:\Users\hp\projet_moodle_auto\src\main.py', 283)

print("\n3. dashboard.py ligne 1867:")
check_indentation(r'C:\Users\hp\projet_moodle_auto\dashboard.py', 1867)

print("\n" + "=" * 70)
