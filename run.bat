@echo off
echo Starting Chat Ledger...
python run.py
if errorlevel 1 (
    echo.
    echo Something went wrong. Make sure Python 3 is installed and on PATH.
    echo Download it from https://www.python.org/downloads/ if needed.
    pause
)
