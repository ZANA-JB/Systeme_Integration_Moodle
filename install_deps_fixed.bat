@echo off
echo ========================================
echo Installation avec pre-built binaries
echo ========================================
echo.

echo Activation environnement...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERREUR: Environnement non trouve
    echo Executez d'abord setup_env_py.bat
    pause
    exit /b 1
)
echo.

echo Mise a jour pip, setuptools et wheel...
python -m pip install --upgrade pip setuptools wheel
echo.

echo Installation NumPy...
pip install numpy
echo.

echo Installation autres dependances...
pip install streamlit
pip install pandas
pip install openpyxl
pip install plotly
pip install matplotlib
pip install reportlab
pip install PyPDF2
pip install requests
pip install schedule
pip install python-dateutil
pip install pytz
echo.

echo ========================================
echo TERMINE! Toutes les dependances installees
echo ========================================
pause
