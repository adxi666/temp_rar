@echo off
echo ========================================
echo FileCompressTool - Web Edition Build
echo ========================================
echo.

REM Install dependencies if not already installed
pip install Flask Pillow

REM Build the web app
python -m PyInstaller --onefile --name "filecompresstool_web" --add-data "templates;templates" --add-data "imagesrc.jpg;." web_app.py

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Executable located at: dist\filecompresstool_web.exe
echo.
pause
