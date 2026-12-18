#!/usr/bin/env bash
# Start the bot in the background with nohup, logging to logs/.
set -euo pipefail

cd "$(dirname "$0")"
PID_FILE="logs/bot.pid"
STDOUT_LOG="logs/stdout.log"

if [ ! -x .venv/bin/python ]; then
    echo "ERROR: .venv is missing. Run ./install.sh first."
    exit 1
fi

if [ ! -f .env ]; then
    echo "ERROR: .env is missing. Run ./install.sh and add your bot token."
    exit 1
fi

mkdir -p logs data backups

if [ -f "$PID_FILE" ]; then
    OLD_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
    if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
        echo "Bot is already running (PID $OLD_PID)."
        exit 0
    fi
    rm -f "$PID_FILE"
fi

echo "==> Starting bot..."
# Use setsid + nohup so the bot keeps running even after you close the app.
setsid nohup .venv/bin/python main.py >> "$STDOUT_LOG" 2>&1 &
NEW_PID=$!
disown "$NEW_PID" 2>/dev/null || true
echo "$NEW_PID" > "$PID_FILE"

sleep 3

if kill -0 "$NEW_PID" 2>/dev/null; then
    echo "✅ Bot started (PID $NEW_PID)."
    echo "   Logs:   tail -f logs/bot.log"
    echo "   Output: tail -f logs/stdout.log"
    echo "   Stop:   ./stop.sh"
else
    rm -f "$PID_FILE"
    echo "❌ Bot exited during startup. Last lines of $STDOUT_LOG:"
    tail -n 30 "$STDOUT_LOG" 2>/dev/null || true
    echo
    echo "Fix the error above, then run ./start.sh again."
    exit 1
fi
