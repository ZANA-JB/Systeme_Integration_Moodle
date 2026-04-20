@echo off
chcp 65001 > nul
echo ============================================================
echo 🚀 DÉMARRAGE DU SYSTÈME DE GESTION DES NOTES 2iE
echo ============================================================
echo.
echo ✅ Encodage UTF-8 activé
echo 📊 Lancement de Streamlit...
echo.
echo 💡 Le dashboard s'ouvrira automatiquement dans votre navigateur
echo 💡 Pour arrêter : Ctrl+C dans cette fenêtre
echo.
echo ============================================================
echo.

py -m streamlit run dashboard.py

pause
