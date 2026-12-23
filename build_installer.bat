@echo off
REM Enterprise Suite — Windows installer builder (PyInstaller)
REM Run AFTER installing Python 3.12+ and: pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name EnterpriseSuite MAIN_LAUNCHER/launcher.py
echo.
echo Installer output: dist\EnterpriseSuite.exe
echo Copy dist\EnterpriseSuite.exe anywhere; the launcher finds apps/ relative to the project folder.
pause