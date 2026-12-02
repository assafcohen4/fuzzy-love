@echo off
cd /d "%~dp0"
python -B -m streamlit run demo.py --server.address localhost --server.port 8502 --browser.gatherUsageStats false --client.toolbarMode minimal
if errorlevel 1 pause
