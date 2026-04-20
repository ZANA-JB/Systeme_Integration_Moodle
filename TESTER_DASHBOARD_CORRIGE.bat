@echo off
echo ========================================
echo TEST DU DASHBOARD CORRIGE
echo ========================================
echo.
echo Demarrage du serveur Streamlit...
echo.
echo Ouvrez votre navigateur sur: http://localhost:8502
echo.
echo Pour arreter: Appuyez sur Ctrl+C
echo.
echo ========================================

cd /d "%~dp0"
python -m streamlit run src\main.py --server.port 8502 --server.headless true

pause
