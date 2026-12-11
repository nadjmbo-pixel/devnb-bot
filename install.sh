#!/usr/bin/env bash
# Install the bot on Termux/Android (or any Linux with Python 3.10+).
set -euo pipefail

cd "$(dirname "$0")"
PROJECT_DIR="$(pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "==> AI Developer Platform bot installer"
echo "    Project: $PROJECT_DIR"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "ERROR: python3 not found."
    if [ -n "${PREFIX:-}" ] && [[ "${PREFIX}" == *com.termux* ]]; then
        echo "On Termux run: pkg update && pkg install python"
    else
        echo "Install Python 3.10+ first."
    fi
    exit 1
fi

PY_VERSION="$("$PYTHON_BIN" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "    Python: $PY_VERSION"
"$PYTHON_BIN" - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("ERROR: Python 3.10 or newer is required.")
PY

echo "==> Creating virtual environment (.venv)"
if [ ! -x .venv/bin/python ]; then
    "$PYTHON_BIN" -m venv .venv
fi

echo "==> Installing dependencies"
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "==> Creating runtime directories"
mkdir -p data logs backups
chmod 700 data logs backups
touch data/.gitkeep logs/.gitkeep backups/.gitkeep

if [ ! -f .env ]; then
    cp .env.example .env
    chmod 600 .env
    echo
    echo "==> Created .env from .env.example"
    echo "    Open .env and set TELEGRAM_BOT_TOKEN (from @BotFather)."
else
    chmod 600 .env || true
    echo "==> Keeping existing .env"
fi

echo "==> Initialising the database"
.venv/bin/python main.py --init-db

chmod +x start.sh stop.sh status.sh 2>/dev/null || true

echo
echo "Done."
echo "1) Edit .env and set TELEGRAM_BOT_TOKEN."
echo "2) Start:  ./start.sh"
echo "3) Send /myid to the bot, put your ID in ADMIN_IDS in .env, then: ./stop.sh && ./start.sh"
echo "4) Check:  ./status.sh"
