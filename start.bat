@echo off
setlocal
cd /d "%~dp0"

echo === Multilingual Feedback Analyzer ===

if not exist "backend\venv" (
    echo Creating Python virtual environment...
    python -m venv backend\venv
)

call backend\venv\Scripts\activate.bat

echo Installing backend dependencies...
pip install -q -r backend\requirements.txt

echo Checking spaCy model...
python -m spacy download xx_ent_wiki_sm 2>nul

if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

echo Starting backend on http://127.0.0.1:8000 ...
start "MFA Backend" cmd /k "cd /d %~dp0backend && call ..\backend\venv\Scripts\activate.bat && uvicorn main:app --reload --host 127.0.0.1 --port 8000"

echo Starting frontend on http://127.0.0.1:5173 ...
start "MFA Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:5173
echo.
echo Close the terminal windows to stop the servers.
