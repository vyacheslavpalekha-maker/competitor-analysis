@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found. Run: python -m venv venv
    exit /b 1
)

echo Installing desktop dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
pip install -r desktop\requirements.txt -q

echo Building executable...
pyinstaller --noconfirm --clean desktop\competitor_desktop.spec

if errorlevel 1 (
    echo [ERROR] Build failed.
    exit /b 1
)

set DIST=dist\CompetitorAnalysis.exe
if not exist "%DIST%" (
    echo [ERROR] Executable not found: %DIST%
    exit /b 1
)

if not exist "dist\.env" (
    if exist ".env" (
        copy /Y ".env" "dist\.env" >nul
        echo Copied .env to dist\
    ) else (
        copy /Y ".env.example" "dist\.env.example" >nul
        echo Place .env next to CompetitorAnalysis.exe before running.
    )
)

echo.
echo Build complete: %CD%\dist\CompetitorAnalysis.exe
echo Copy .env to dist\ if not already present.
endlocal
