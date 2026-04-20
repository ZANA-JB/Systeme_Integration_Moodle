#!/usr/bin/env python3
"""Lance l'application Streamlit directement"""
import subprocess
import sys
import os

os.chdir(r'C:\Users\hp\projet_moodle_auto')

# Lancer streamlit
result = subprocess.run(
    [sys.executable, '-m', 'streamlit', 'run', 'main.py'],
    capture_output=False,
    text=True
)

sys.exit(result.returncode)
