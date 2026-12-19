#!/usr/bin/env bash
# Review Intelligence dashboard: one-command launcher for macOS and Linux.
# First run creates .venv and installs the requirements (a few minutes); later runs start in seconds.
set -e
cd "$(dirname "$0")"

PY=""
for c in python3.13 python3.12 python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info[:2] in ((3,12),(3,13)) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Python 3.12 or 3.13 was not found. Install it from https://www.python.org/downloads/ and run this again."
  exit 1
fi

[ -x .venv/bin/python ] || { echo "Creating the virtual environment..."; "$PY" -m venv .venv; }
echo "Installing requirements (first run takes a few minutes)..."
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
.venv/bin/python check_setup.py

echo
echo "Starting the dashboard. It opens in your browser at http://localhost:8501"
echo "(localhost means this computer only; to share, send the live demo link in README.md)."
echo "Press Ctrl+C to stop it."
exec .venv/bin/python -m streamlit run app.py
