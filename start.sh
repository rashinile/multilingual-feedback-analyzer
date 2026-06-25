#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

echo "=== Multilingual Feedback Analyzer ==="

if [ ! -d "$BACKEND/venv" ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv "$BACKEND/venv" 2>/dev/null || python -m venv "$BACKEND/venv"
fi

# shellcheck source=/dev/null
source "$BACKEND/venv/bin/activate"

echo "Installing backend dependencies..."
pip install -q -r "$BACKEND/requirements.txt"

echo "Checking spaCy model..."
python -m spacy download xx_ent_wiki_sm 2>/dev/null || true

if [ ! -d "$FRONTEND/node_modules" ]; then
  echo "Installing frontend dependencies..."
  (cd "$FRONTEND" && npm install)
fi

cleanup() {
  echo ""
  echo "Shutting down..."
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  exit 0
}
trap cleanup SIGINT SIGTERM

echo "Starting backend on http://127.0.0.1:8000 ..."
(cd "$BACKEND" && uvicorn main:app --reload --host 127.0.0.1 --port 8000) &
BACKEND_PID=$!

echo "Starting frontend on http://127.0.0.1:5173 ..."
(cd "$FRONTEND" && npm run dev) &
FRONTEND_PID=$!

echo ""
echo "Backend:  http://127.0.0.1:8000"
echo "Frontend: http://127.0.0.1:5173"
echo "API docs: http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers."

wait
