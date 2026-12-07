# Packaging with PyInstaller (Windows)

This project includes a helper script to create a single-file Windows executable using PyInstaller.

Prerequisites:
- Python 3.10+ installed
- Virtual environment recommended

Steps:
1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install requirements (including pyinstaller):

```powershell
pip install -r requirements.txt
```

3. Build the executable (Windows):

```powershell
cd scripts
./build_exe.bat
```

Output:
- `dist\AUV_Simulator.exe` will contain the single-file executable.

Notes:
- If your system is missing OpenGL drivers or GLUT, the generated binary may fail to run on other machines. Test on target systems.
- To include additional data files, adjust the `pyinstaller` command with `--add-data` flags.
