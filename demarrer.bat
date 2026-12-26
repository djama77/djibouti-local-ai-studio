@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   Djibouti Local AI Studio - Demarrage
echo ==========================================

where python >nul 2>nul
if errorlevel 1 (
    echo ERREUR : Python n'est pas trouve.
    echo Installez Python puis relancez ce fichier.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creation de l'environnement Python...
    python -m venv .venv
    if errorlevel 1 (
        echo Impossible de creer l'environnement.
        pause
        exit /b 1
    )
)

echo Installation ou verification des dependances...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Echec de l'installation des dependances.
    pause
    exit /b 1
)

echo Lancement de l'application...
".venv\Scripts\python.exe" -m streamlit run app.py

pause
