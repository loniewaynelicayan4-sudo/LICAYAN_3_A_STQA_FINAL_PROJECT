@echo off
cd /d "%~dp0"
rem Firefox first (optional); Chrome last so results.json reflects Chrome.
rem Each full run also rebuilds the documents automatically.
python -m pytest --browser-name firefox --html=reports/test_report_firefox.html
python -m pytest --browser-name chrome
pause
