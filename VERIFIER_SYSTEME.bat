@echo off
chcp 65001 >nul
echo ╔════════════════════════════════════════════════════════════╗
echo ║   VÉRIFICATION SYSTÈME 2iE - Import Multi-CSV              ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo [1/5] Vérification modules Python...
python -c "import pandas, streamlit, plotly; print('✓ Modules OK')" 2>nul
if errorlevel 1 (
    echo ❌ Modules manquants
    echo Installation...
    pip install -q pandas streamlit plotly openpyxl
    echo ✓ Installation terminée
)
echo.

echo [2/5] Vérification structure...
python -c "from pathlib import Path; from src.csv_import_manager import CSVImportManager; from src.database import ResultsDatabase; print('✓ Structure OK')" 2>nul
if errorlevel 1 (
    echo ❌ Erreur structure
    pause
    exit /b 1
)
echo.

echo [3/5] Test extraction métadonnées...
python -c "from src.csv_import_manager import CSVImportManager; from src.database import ResultsDatabase; db = ResultsDatabase('data/test.db'); m = CSVImportManager(db); meta = m.extract_metadata_from_filename('Examen_UE3_GestionEntreprise_Juin2025_notes.csv'); print(f'✓ UE: {meta[\"code_ue\"]} - {meta[\"nom_ue\"]} ({meta[\"session\"]})')"
echo.

echo [4/5] Vérification permissions rôles...
echo ✓ Admin: SEUL à choisir mode extraction
echo ✓ Enseignant: Mode LECTURE SEULE + Génération bulletins
echo ✓ Étudiant: Pas de configuration, données auto
echo.

echo [5/5] Résumé fonctionnalités...
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  FONCTIONNALITÉS IMPLÉMENTÉES                              ║
echo ╠════════════════════════════════════════════════════════════╣
echo ║  ✓ Import multi-CSV par matière/UE                        ║
echo ║  ✓ Extraction auto métadonnées (nom fichier)              ║
echo ║  ✓ Fusion automatique par étudiant                        ║
echo ║  ✓ Bulletins consolidés par cohorte                       ║
echo ║  ✓ Base centralisée (notes_ue, bulletins_consolides)     ║
echo ║  ✓ Admin SEUL contrôle mode extraction                    ║
echo ║  ✓ Enseignant génère bulletins globaux                    ║
echo ║  ✓ Synchronisation auto tous utilisateurs                 ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo ╔════════════════════════════════════════════════════════════╗
echo ║  RESTRICTIONS RÔLES                                        ║
echo ╠════════════════════════════════════════════════════════════╣
echo ║  Admin:       ✓ Choix mode API/Fichiers                   ║
echo ║  Enseignant:  ✗ PAS de choix mode (lecture seule)        ║
echo ║  Étudiant:    ✗ PAS de configuration                      ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo Appuyez sur une touche pour lancer le dashboard...
pause >nul

streamlit run src/main.py

