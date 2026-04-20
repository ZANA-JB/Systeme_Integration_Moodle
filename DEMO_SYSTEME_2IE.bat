@echo off
echo ==========================================
echo  DEMONSTRATION SYSTEME 2iE - Multi-CSV
echo ==========================================
echo.

echo [1/4] Test import du module CSV Manager...
python -c "from src.csv_import_manager import CSVImportManager; print('✓ Module charge avec succes')" 2>nul
if errorlevel 1 (
    echo ❌ Erreur: Module CSV Manager non trouve
    echo.
    echo Installation des dependances...
    pip install -q pandas
    pip install -q streamlit
    pip install -q plotly
    pip install -q openpyxl
)
echo.

echo [2/4] Test base de donnees...
python -c "from src.database import ResultsDatabase; db = ResultsDatabase('data/demo.db'); print('✓ Base de donnees initialisee')" 2>nul
if errorlevel 1 (
    echo ❌ Erreur initialisation BD
    pause
    exit /b 1
)
echo.

echo [3/4] Test extraction metadonnees...
python -c "from src.csv_import_manager import CSVImportManager; from src.database import ResultsDatabase; db = ResultsDatabase('data/demo.db'); m = CSVImportManager(db); meta = m.extract_metadata_from_filename('Examen_UE3_GestionEntreprise_Juin2025_notes.csv'); print(f'✓ Code UE: {meta[\"code_ue\"]} - Nom: {meta[\"nom_ue\"]} - Session: {meta[\"session\"]}')"
echo.

echo [4/4] Lancement du dashboard...
echo.
echo ==========================================
echo  OUVERTURE DU DASHBOARD
echo ==========================================
echo.
echo Identifiants par defaut:
echo   Admin:      admin / admin123
echo   Enseignant: prof1 / prof123
echo   Etudiant:   etudiant1 / etud123
echo.
echo Le dashboard va s'ouvrir dans votre navigateur...
echo.
timeout /t 3 /nobreak >nul

streamlit run src/main.py

pause
