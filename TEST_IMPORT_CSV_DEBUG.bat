@echo off
chcp 65001 > nul
echo ════════════════════════════════════════════════════════════
echo   TEST IMPORT - FORMAT MOODLE COMPLET
echo ════════════════════════════════════════════════════════════
echo.
echo COLONNES MOODLE SUPPORTÉES:
echo   ✓ Nom + Prénom (séparés ou combinés)
echo   ✓ État, Commencé le, Terminé, Temps utilisé
echo   ✓ Note/20,00 (note finale)
echo   ✓ Q.1/50 ... Q.50/50 (questions ignorées)
echo.
echo FICHIERS SUPPORTÉS:
echo   ✓ Excel: .xlsx, .xls
echo   ✓ CSV avec TAB, virgule, point-virgule
echo   ✓ Tous encodages (UTF-8, Latin-1, Windows-1252)
echo.
echo EXEMPLE NOM FICHIER MOODLE:
echo   "Sujet d'examen UE 1 Elaboration de projet-Juin 2025_
echo    Sujet d'Examen UE 1 Elaboration de Projet-notes.xlsx"
echo.
echo   Le système extrait automatiquement:
echo   - Code UE: UE1
echo   - Nom matière: Elaboration de projet
echo   - Session: Juin 2025
echo.
echo INSTRUCTIONS:
echo.
echo 1. Connectez-vous: admin / admin123
echo 2. Uploadez votre fichier Moodle (.xlsx ou .csv)
echo 3. Cliquez "Lancer l'Import"
echo 4. Les logs montrent EXACTEMENT ce qui est traité
echo.
echo ════════════════════════════════════════════════════════════
echo.
pause

cd /d "%~dp0"
python -m streamlit run src\main.py --server.port 8504

pause
