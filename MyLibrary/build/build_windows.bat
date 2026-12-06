@echo off
setlocal
cd /d "%~dp0.."

REM Build on Windows with Python 3.8.10 (64-bit).
python -m pip install --upgrade "pip<24"
python -m pip install -r requirements.txt
python -m pip install "pyinstaller==5.13.2"

if exist build\MyHomeLibrary.spec del build\MyHomeLibrary.spec
python -m PyInstaller --noconfirm --clean --windowed --onefile ^
  --name MyHomeLibrary ^
  --add-data "database\schema.sql;database" ^
  --add-data "assets;assets" ^
  --add-data "data;data" ^
  --hidden-import PyQt5.sip ^
  main.py

if errorlevel 1 (
  echo BUILD FAILED.
  pause
  exit /b 1
)
echo.
echo EXE created: dist\MyHomeLibrary.exe
echo Next: compile build\MyHomeLibrary_Setup.iss with Inno Setup.
pause
