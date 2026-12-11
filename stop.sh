#!/usr/bin/env bash
# Stop the bot started by start.sh.
set -euo pipefail

cd "$(dirname "$0")"
PID_FILE="logs/bot.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "Bot is not running (no PID file)."
    exit 0
fi

PID="$(cat "$PID_FILE" 2>/dev/null || true)"
if [ -z "$PID" ] || ! kill -0 "$PID" 2>/dev/null; then
    echo "Bot is not running (stale PID file removed)."
    rm -f "$PID_FILE"
    exit 0
fi

echo "==> Stopping bot (PID $PID)..."
kill -TERM "$PID" 2>/dev/null || true

for _ in $(seq 1 15); do
    if ! kill -0 "$PID" 2>/dev/null; then
        break
    fi
    sleep 1
done

if kill -0 "$PID" 2>/dev/null; then
    echo "Bot did not stop gracefully; sending SIGKILL."
    kill -KILL "$PID" 2>/dev/null || true
    sleep 1
fi

rm -f "$PID_FILE"
echo "✅ Bot stopped."
