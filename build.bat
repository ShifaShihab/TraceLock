@echo off
:: ============================================================
::  TraceLock — Build Script (Fixed)
::  Run this from the project root folder.
:: ============================================================

echo.
echo  ==========================================
echo   TraceLock Build Script
echo   Building TraceLock.exe ...
echo  ==========================================
echo.

:: Step 1 — Install dependencies
echo [1/3] Installing dependencies...
python -m pip install pyinstaller customtkinter reportlab pillow --quiet
if %errorlevel% neq 0 (
    echo ERROR: pip failed. Make sure Python is installed and on PATH.
    pause
    exit /b 1
)

:: Step 2 — Check required files
echo [2/3] Checking build files...
if not exist "tracelock.ico" (
    echo ERROR: tracelock.ico not found in project root!
    pause
    exit /b 1
)
if not exist "version_info.txt" (
    echo ERROR: version_info.txt not found in project root!
    pause
    exit /b 1
)
if not exist "tracelock.spec" (
    echo ERROR: tracelock.spec not found in project root!
    pause
    exit /b 1
)

:: Step 3 — Run PyInstaller via python -m (always works regardless of PATH)
echo [3/3] Running PyInstaller...
python -m PyInstaller tracelock.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo  ERROR: Build failed. Check output above.
    pause
    exit /b 1
)

echo.
echo  ==========================================
echo   SUCCESS!
echo   Your exe is at:  dist\TraceLock.exe
echo  ==========================================
echo.
pause