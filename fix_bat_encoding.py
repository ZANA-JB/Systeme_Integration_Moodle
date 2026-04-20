# -*- coding: utf-8 -*-
import sys

bat = """@echo off
chcp 65001 > nul
cls
echo ============================================================
echo      DIAGNOSTIC DES INDICATEURS DE PERFORMANCE
echo ============================================================
echo.

python diagnostic_indicateurs.py

echo.
echo Appuyez sur une touche pour quitter...
pause > nul
"""

try:
    with open('DIAGNOSTIQUER_INDICATEURS.bat', 'w', encoding='utf-8') as f:
        f.write(bat)
    print("Fixed BAT file")
    sys.exit(0)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
