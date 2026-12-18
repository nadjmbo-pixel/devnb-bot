#!/usr/bin/env python3
"""One-time helper: make the first person who messages the bot its admin.

This exists so the owner never has to copy a numeric Telegram ID by hand.
It is safe to leave running: once ``ADMIN_IDS`` is set it refuses to change it
unless ``--force`` is passed. It never prints or logs the bot token.

Usage::

    .venv/bin/python scripts/claim_admin.py --timeout 7200
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"
STATE_FILE = ROOT / "logs" / "claim_admin.json"


def read_token() -> str:
    if not ENV_FILE.exists():
        raise SystemExit(".env is missing")
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("TELEGRAM_BOT_TOKEN is missing from .env")


def current_admin_ids() -> str:
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("ADMIN_IDS="):
            return line.split("=", 1)[1].strip()
    return ""


def write_admin_ids(user_id: int) -> None:
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines()
    updated: list[str] = []
    replaced = False
    for line in lines:
        if line.startswith("ADMIN_IDS="):
            updated.append(f"ADMIN_IDS={user_id}")
            replaced = True
        else:
            updated.append(line)
    if not replaced:
        updated.append(f"ADMIN_IDS={user_id}")
    ENV_FILE.write_text("\n".join(updated) + "\n", encoding="utf-8")
    try:
        os.chmod(ENV_FILE, 0o600)
    except OSError:
        pass


def api(token: str, method: str, **params: object) -> dict:
    data = urllib.parse.urlencode(params).encode()
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}", data=data
    )
    with urllib.request.urlopen(request, timeout=70) as response:
        return json.load(response)


def send(token: str, chat_id: int, text: str) -> None:
    try:
        api(token, "sendMessage", chat_id=chat_id, text=text)
    except Exception as exc:  # noqa: BLE001 - confirmation is best effort
        print(f"warning: could not send confirmation: {type(exc).__name__}")


def save_state(payload: dict) -> None:
    try:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Promote the first human who messages the bot")
    parser.add_argument("--timeout", type=int, default=7200, help="seconds to wait (default 7200)")
    parser.add_argument("--force", action="store_true", help="overwrite an existing ADMIN_IDS")
    parser.add_argument("--no-start", action="store_true", help="do not start the bot afterwards")
    args = parser.parse_args()

    token = read_token()
    if current_admin_ids() and not args.force:
        print("ADMIN_IDS is already configured; nothing to do.")
        return 0

    deadline = time.monotonic() + max(60, args.timeout)
    offset = 0
    print("Waiting for the first private message... (token hidden)")

    while time.monotonic() < deadline:
        try:
            payload = api(
                token,
                "getUpdates",
                timeout=50,
                offset=offset,
                allowed_updates=json.dumps(["message"]),
            )
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")
            if exc.code == 409:
                print("Another process is polling with this token. Stop the bot first.")
                return 2
            print(f"Telegram HTTP error {exc.code}: {body[:200]}")
            time.sleep(5)
            continue
        except Exception as exc:  # noqa: BLE001 - network hiccups
            print(f"network error: {type(exc).__name__}")
            time.sleep(5)
            continue

        if not payload.get("ok"):
            time.sleep(5)
            continue

        for update in payload.get("result") or []:
            offset = max(offset, int(update.get("update_id", 0)) + 1)
            message = update.get("message") or {}
            sender = message.get("from") or {}
            chat = message.get("chat") or {}
            user_id = sender.get("id")
            if not user_id or sender.get("is_bot"):
                continue
            if chat.get("type") != "private":
                continue

            write_admin_ids(int(user_id))
            name = sender.get("first_name") or sender.get("username") or "there"
            send(
                token,
                int(user_id),
                f"✅ تم ربطك كمدير للبوت يا {name}.\n\n"
                "كل شيء جاهز. أرسل /admin للوحة التحكم، أو /start للقائمة.",
            )
            save_state(
                {
                    "admin_id": int(user_id),
                    "username": sender.get("username"),
                    "first_name": sender.get("first_name"),
                    "claimed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
            )
            print(f"ADMIN_IDS set to {user_id}. Starting the bot...")
            if not args.no_start:
                subprocess.run([str(ROOT / "start.sh")], cwd=ROOT, timeout=60, check=False)
            return 0

    print("Timed out without receiving a private message.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
