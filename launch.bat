@echo off
cd /d "C:\Users\hp\projet_moodle_auto"
echo ✅ Lancement de l'application Streamlit...
echo.
python test_syntax_check.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur de syntaxe détectée!
    pause
    exit /b 1
)
echo.
echo ✅ La syntaxe est correcte! Lancement de Streamlit...
echo.
py -m streamlit run main.py
pause
