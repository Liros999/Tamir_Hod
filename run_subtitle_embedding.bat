@echo off
echo ========================================
echo Subtitle Embedding for Tamir-Hod Project
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.6+ from https://python.org
    pause
    exit /b 1
)

echo Python found. Checking FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg not found in PATH
    echo The script will try to find FFmpeg in common locations
    echo If it fails, please install FFmpeg from https://ffmpeg.org/download.html
    echo.
    pause
)

echo.
echo Starting subtitle embedding process...
echo This may take a while depending on video sizes...
echo.

python embed_subtitles.py

echo.
echo Process complete! Check the log file for details.
echo.
pause


