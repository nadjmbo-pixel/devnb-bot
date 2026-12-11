#!/usr/bin/env bash
# Show whether the bot is running and the last log lines.
set -euo pipefail

cd "$(dirname "$0")"
PID_FILE="logs/bot.pid"

if [ -f "$PID_FILE" ]; then
    PID="$(cat "$PID_FILE" 2>/dev/null || true)"
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        echo "✅ Bot is running (PID $PID)."
        echo "--- last 10 log lines ---"
        tail -n 10 logs/bot.log 2>/dev/null || echo "(no log file yet)"
        exit 0
    fi
fi

echo "⛔ Bot is not running."
echo "Start it with: ./start.sh"
exit 1
