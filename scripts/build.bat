@echo off
REM Build a standalone MeasurementConverter.exe on Windows
cd /d "%~dp0.."

if not exist .venv (
  python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements-build.txt
python -m PyInstaller --noconfirm MeasurementConverter.spec

echo.
echo Build complete.
echo   Output: dist\MeasurementConverter\MeasurementConverter.exe
echo   (folder form — copy the whole MeasurementConverter folder, or zip it)
dir dist
