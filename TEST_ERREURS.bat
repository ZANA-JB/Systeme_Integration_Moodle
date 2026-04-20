@echo off
echo ============================================================
echo Test des fichiers Python
echo ============================================================
echo.
echo Test 1: Verification syntaxe...
python verify_syntax.py
echo.
echo.
echo Test 2: Affichage dernieres lignes dashboard.py...
python show_last_lines.py
echo.
echo.
echo Test 3: Test d'imports...
python test_imports.py
echo.
echo ============================================================
pause
