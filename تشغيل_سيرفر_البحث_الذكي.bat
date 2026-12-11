@echo off
chcp 65001 > nul
title Joe Store NLP - Local Bilingual Search Engine
cd /d "%~dp0"
echo ============================================================
echo   Joe Store Local + LexiSearch NLP (:8000)
echo   Starting server and opening Joe Store in your browser...
echo ============================================================

if exist ".venv\Scripts\python.exe" (
    set "PY_EXE=.venv\Scripts\python.exe"
) else (
    set "PY_EXE=python"
)

%PY_EXE% -c "import fastapi, uvicorn, sklearn, rapidfuzz" 2>nul
if errorlevel 1 (
    echo Installing required Python NLP dependencies...
    %PY_EXE% -m pip install -r requirements.txt
)

%PY_EXE% manage.py serve --host 127.0.0.1 --port 8000 --open-browser
pause
