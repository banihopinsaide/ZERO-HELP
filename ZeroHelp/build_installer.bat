@echo off
setlocal
cd /d "%~dp0"
echo [1/3] Installing PyInstaller...
py -m pip install --upgrade pyinstaller
if errorlevel 1 goto failed
echo [2/3] Building ZERO HELP...
py -m PyInstaller --noconfirm --clean --windowed --name "ZeroHelp" src\zero_help.py
if errorlevel 1 goto failed
echo [3/3] Building Windows installer...
set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
  echo Inno Setup 6 was not found. Install it from https://jrsoftware.org/isinfo.php
  echo Then run this file again.
  pause
  exit /b 2
)
"%ISCC%" installer\ZeroHelp.iss
if errorlevel 1 goto failed
echo.
echo Installer created in the dist folder.
pause
exit /b 0
:failed
echo Build failed. Read the error above.
pause
exit /b 1
