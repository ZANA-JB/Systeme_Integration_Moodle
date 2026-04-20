# -*- coding: utf-8 -*-
"""Trouve la ligne d'une méthode dans un fichier"""
import sys

file_path = "src/database.py"
search_term = "calculer_indicateurs"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()
    
for i, line in enumerate(lines, 1):
    if search_term in line.lower():
        print(f"Ligne {i}: {line.rstrip()}")
        # Afficher les 5 lignes suivantes
        for j in range(i, min(i+5, len(lines)+1)):
            if j <= len(lines):
                print(f"Ligne {j}: {lines[j-1].rstrip()}")
        print()
