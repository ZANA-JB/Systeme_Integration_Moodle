@echo off
chcp 65001 > nul
title Résumé des Corrections Appliquées

cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe afficher_resume_corrections.py
) else if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe afficher_resume_corrections.py
) else (
    python afficher_resume_corrections.py
)

pause
