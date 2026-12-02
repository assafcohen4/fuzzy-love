@echo off
cd /d "%~dp0"
python -B -m streamlit run main.py --server.address localhost --browser.gatherUsageStats false --client.toolbarMode minimal
if errorlevel 1 pause
