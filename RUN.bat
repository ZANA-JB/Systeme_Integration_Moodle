@echo off
cd /d "C:\Users\hp\projet_moodle_auto"
python quick_restore.py && py -m streamlit run main.py
pause
