@echo off
chcp 65001 > nul
cd /d "%~dp0"

echo ===== Building MasterOfFolders.exe =====
"C:\Users\Omega\AppData\Local\Programs\Python\Python312\Scripts\pyinstaller.exe" --onefile --windowed ^
  --name "MasterOfFolders" ^
  --icon assets\logo.ico ^
  --add-data "models;models" ^
  --add-data "core;core" ^
  --add-data "ui;ui" ^
  --add-data "assets;assets" ^
  --hidden-import PyQt6.QtSvg ^
  --hidden-import PyQt6.QtSvgWidgets ^
  main.py

echo.
echo ===== Done! =====
echo File: %~dp0dist\MasterOfFolders.exe
pause
