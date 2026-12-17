#!/bin/sh
cd "$(dirname "$0")"
# Firefox first (optional); Chrome last so results.json reflects Chrome.
# Each full run also rebuilds the documents automatically.
python -m pytest --browser-name firefox --html=reports/test_report_firefox.html
python -m pytest --browser-name chrome
