@echo off
chcp 65001 > nul
cd /d "C:\Users\hp\projet_moodle_auto"

echo ================================================
echo  🔄 Restauration du dashboard depuis le backup
echo ================================================
echo.

python restore_dashboard.py
if errorlevel 1 (
    echo.
    echo ❌ Erreur lors de la restauration!
    pause
    exit /b 1
)

echo.
echo ✅ Dashboard restauré! Lancement de Streamlit...
echo.
echo 💡 Accédez à: http://localhost:8501
echo.
py -m streamlit run main.py
