@echo off
REM Build a single-file executable using PyInstaller (Windows)
REM Requires pyinstaller in the active Python environment.
set PYTHON=python
%PYTHON% -m pip install --upgrade pyinstaller
%PYTHON% -m pyinstaller --onefile --windowed --name AUV_Simulator app\main.py
echo Build finished. Output in dist\AUV_Simulator.exe
pause
