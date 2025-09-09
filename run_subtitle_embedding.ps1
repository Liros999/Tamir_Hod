# PowerShell script for Subtitle Embedding
# Tamir-Hod Project

param(
    [switch]$Force,
    [switch]$Help
)

if ($Help) {
    Write-Host @"
Subtitle Embedding Script for Tamir-Hod Project
===============================================

Usage:
    .\run_subtitle_embedding.ps1 [-Force] [-Help]

Parameters:
    -Force    : Overwrite existing output files
    -Help     : Show this help message

This script will:
- Find all video-subtitle pairs in subfolders
- Embed subtitles using FFmpeg
- Create output videos with '_with_subs' suffix
- Log all operations to 'subtitle_embedding.log'

Requirements:
- Python 3.6+
- FFmpeg installed and accessible

"@
    exit 0
}

# Set execution policy for this session
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Subtitle Embedding for Tamir-Hod Project" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not accessible"
    }
} catch {
    Write-Host "✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.6+ from https://python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check FFmpeg installation
Write-Host "Checking FFmpeg installation..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ FFmpeg found in PATH" -ForegroundColor Green
    } else {
        Write-Host "⚠ WARNING: FFmpeg not found in PATH" -ForegroundColor Yellow
        Write-Host "The script will try to find FFmpeg in common locations" -ForegroundColor Yellow
        Write-Host "If it fails, please install FFmpeg from https://ffmpeg.org/download.html" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ WARNING: FFmpeg not found in PATH" -ForegroundColor Yellow
    Write-Host "The script will try to find FFmpeg in common locations" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Starting subtitle embedding process..." -ForegroundColor Green
Write-Host "This may take a while depending on video sizes..." -ForegroundColor Yellow
Write-Host ""

# Run the Python script
try {
    if ($Force) {
        Write-Host "Force mode enabled - will overwrite existing files" -ForegroundColor Yellow
        $env:FORCE_OVERWRITE = "1"
    }
    
    python embed_subtitles.py
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✓ Process completed successfully!" -ForegroundColor Green
        Write-Host "Check 'subtitle_embedding.log' for detailed information" -ForegroundColor Cyan
    } else {
        Write-Host ""
        Write-Host "✗ Process failed with exit code: $LASTEXITCODE" -ForegroundColor Red
        Write-Host "Check the error messages above and 'subtitle_embedding.log'" -ForegroundColor Red
    }
} catch {
    Write-Host ""
    Write-Host "✗ ERROR: Failed to run subtitle embedding script" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Read-Host "Press Enter to exit"


