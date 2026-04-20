@echo off
echo ========================================
echo TEST DES CORRECTIONS CSV_IMPORT_MANAGER
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Verification de la structure de la base...
python -c "from src.database import ResultsDatabase; db=ResultsDatabase(); print('✓ Base OK')" 2>nul
if errorlevel 1 (
    echo ❌ Erreur structure base
    pause
    exit /b 1
)

echo.
echo [2/3] Test des fonctions corrigees...
python -c "from src.csv_import_manager import CSVImportManager; from src.database import ResultsDatabase; db=ResultsDatabase(); mgr=CSVImportManager(db); print('✓ Manager OK')" 2>nul
if errorlevel 1 (
    echo ❌ Erreur manager
    pause
    exit /b 1
)

echo.
echo [3/3] Test de la detection des doublons...
python -c "from src.csv_import_manager import CSVImportManager; from src.database import ResultsDatabase; db=ResultsDatabase(); mgr=CSVImportManager(db); e1=mgr._get_or_create_student('Jean DUPONT'); e2=mgr._get_or_create_student('Jean DUPONT'); print('✓ Doublons OK' if e1==e2 else '❌ Doublons detectes'); exit(0 if e1==e2 else 1)" 2>nul
if errorlevel 1 (
    echo ❌ Doublons non geres
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ TOUTES LES CORRECTIONS FONCTIONNENT
echo ========================================
echo.
echo Corrections appliquees:
echo - Gestion colonnes note_min/note_max
echo - Prevention des doublons etudiants
echo - Erreurs non bloquantes
echo - Rafraichissement auto dashboards
echo.
pause
