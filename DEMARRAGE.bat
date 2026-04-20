@echo off
echo.
echo ========================================================================
echo   DEMARRAGE RAPIDE - Projet Moodle Auto v2.0
echo ========================================================================
echo.
echo Ce script va :
echo   1. Installer les dependances necessaires
echo   2. Tester les ameliorations (PDF + Extraction)
echo   3. Lancer l'application Streamlit
echo.
echo ========================================================================
echo.
pause
echo.

echo [ETAPE 1/4] Installation des dependances...
echo -----------------------------------------------------------------------
py -m pip install requests --quiet
if %ERRORLEVEL% EQU 0 (
    echo [OK] Dependances installees avec succes
) else (
    echo [ERREUR] Echec installation. Verifiez que Python est installe.
    pause
    exit /b 1
)
echo.

echo [ETAPE 2/4] Test generation PDF UTF-8...
echo -----------------------------------------------------------------------
py test_pdf.py
echo.
pause
echo.

echo [ETAPE 3/4] Test module d'extraction...
echo -----------------------------------------------------------------------
py test_extract.py
echo.
pause
echo.

echo [ETAPE 4/4] Lancement de l'application Streamlit...
echo -----------------------------------------------------------------------
echo.
echo L'application va s'ouvrir dans votre navigateur.
echo.
echo MODE PRODUCTION ACTIVE (Base de donnees SQLite)
echo.
echo Identifiants de test :
echo   - Admin      : admin / admin123
echo   - Enseignant : prof1 / prof123
echo   - Etudiant   : etudiant1 / etud123
echo.
echo Pour utiliser l'API Moodle :
echo   1. Cocher "Utiliser l'API Moodle Web Services"
echo   2. Entrer l'URL et le token
echo   3. Cliquer "Extraire depuis Moodle"
echo.
echo Documentation complete dans :
echo   - INSTALL.md (installation)
echo   - GUIDE_API.md (configuration API)
echo   - RESUME.md (vue d'ensemble)
echo   - INDEX.md (navigation)
echo.
echo ========================================================================
echo.
pause

set PRODUCTION_MODE=True
cd src
py -m streamlit run main.py
