#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

PY=".venv/bin/python"
if [ ! -x "$PY" ]; then PY="python3"; fi

echo "[1/2] Menyiapkan database SQLite (otomatis) ..."
"$PY" -m app.seed

echo "[2/2] Server di http://127.0.0.1:8000 (login: admin / admin123). Ctrl+C untuk berhenti."
"$PY" -m uvicorn app.main:app --host 127.0.0.1 --port 8000