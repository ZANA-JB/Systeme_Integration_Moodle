@echo off
chcp 65001 >nul
echo =====================================
echo CORRECTION COMPLETE DU DASHBOARD
echo =====================================
echo.

py fix_all_dashboard_issues.py

echo.
echo =====================================
pause
