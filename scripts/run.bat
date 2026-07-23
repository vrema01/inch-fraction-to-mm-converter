@echo off
REM Run Measurement Converter from source on Windows
cd /d "%~dp0.."
if not exist .venv (
  python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install -q -r requirements.txt
set PYTHONPATH=src
python -m measurement_converter
