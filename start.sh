#!/usr/bin/env bash
# Startet die Samsung Smart Remote GUI mit dem SYSTEM-Python.
# Grund: der System-Python (Tk 8.6) rendert Farb-Emojis im tk.Button-Text
# nativ farbig; der Projekt-Venv (Tk 9.0.4) zeigt dafür weiße Tofu-Boxen.
# websocket und requests sind im System-Python vorhanden (gemessen 25.12.2026).
set -euo pipefail
cd "$(dirname "$0")"

if [ -x /usr/bin/python3 ]; then
    PY=/usr/bin/python3
elif command -v python3 >/dev/null 2>&1; then
    PY="$(command -v python3)"
else
    echo "Kein Python gefunden." >&2
    exit 1
fi

exec "$PY" main.py "$@"