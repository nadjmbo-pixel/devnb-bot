from __future__ import annotations

import html
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OWNER = os.getenv("GITHUB_OWNER", "nadjmbo-pixel")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "@nbmodss")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
STATE_PATH = Path(".github/telegram-release-state.json")
GITHUB_API = "https://api.github.com"


def request_json(url: str, *, token: str = "", payload: dict[str, Any] | None = None) -> tuple[Any, dict[str, str]]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "NB-Auto-Publisher/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urlopen(req, timeout=25) as response:
            raw = response.read().decode("utf-8")
            return (json.loads(raw) if raw else {}), dict(response.headers.items())
    except HTTPError as exc:
        if exc.code == 404:
            return None, {}
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Network request failed: {exc.reason}") from exc


def list_public_repositories() -> list[dict[str, Any]]:
    repositories: list[dict[str, Any]] = []
    page = 1
    while True:
        query = urlencode({"per_page": 100, "page": page, "type": "public", "sort": "updated"})
        batch, _ = request_json(f"{GITHUB_API}/users/{OWNER}/repos?{query}", token=GITHUB_TOKEN)
        if not isinstance(batch, list) or not batch:
            break
        repositories.extend(
            repo for repo in batch
            if not repo.get("archived") and not repo.get("fork") and repo.get("visibility", "public") == "public"
        )
        if len(batch) < 100:
            break
        page += 1
    return repositories


def latest_release(full_name: str) -> dict[str, Any] | None:
    releases, _ = request_json(
        f"{GITHUB_API}/repos/{full_name}/releases?per_page=1",
        token=GITHUB_TOKEN,
    )
    if not isinstance(releases, list) or not releases:
        return None
    release = releases[0]
    if release.get("draft") or not release.get("tag_name"):
        return None
    return release


def clean_release_notes(value: str, limit: int = 320) -> str:
    value = re.sub(r"```.*?```", " ", value or "", flags=re.DOTALL)
    value = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"[#>*_`~]", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > limit:
        value = value[: limit - 1].rsplit(" ", 1)[0] + "…"
    return value


def send_telegram_message(text: str, buttons: list[list[dict[str, str]]]) -> None:
    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": buttons},
    }
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    req = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "NB-Auto-Publisher/1.0"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Telegram API returned HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Telegram network request failed: {exc.reason}") from exc
    if not result.get("ok"):
        raise RuntimeError(f"Telegram rejected the message: {result.get('description', 'unknown error')}")


def build_announcement(repo: dict[str, Any], release: dict[str, Any]) -> tuple[str, list[list[dict[str, str]]]]:
    full_name = repo["full_name"]
    project_name = repo["name"]
    tag = str(release.get("tag_name", "New release"))
    title = str(release.get("name") or tag)
    repo_url = repo.get("html_url") or f"https://github.com/{full_name}"
    release_url = release.get("html_url") or repo_url
    assets = release.get("assets") or []
    apk = next(
        (asset.get("browser_download_url") for asset in assets
         if str(asset.get("name", "")).lower().endswith(".apk") and asset.get("browser_download_url")),
        None,
    )
    description = clean_release_notes(str(repo.get("description") or ""), 180)
    notes = clean_release_notes(str(release.get("body") or ""), 320)

    lines = [
        f"🚀 <b>{html.escape(project_name)} — {html.escape(title)}</b>",
        f"<code>{html.escape(tag)}</code>",
    ]
    if description:
        lines.extend(["", html.escape(description)])
    if notes:
        lines.extend(["", f"<b>What's new</b>", html.escape(notes)])
    lines.extend(["", "📦 <b>New version available</b>"])
    message = "\n".join(lines)

    buttons: list[list[dict[str, str]]] = []
    if apk:
        buttons.append([{"text": "⬇️ Download APK", "url": apk}])
    else:
        buttons.append([{"text": "📦 View release", "url": release_url}])
    buttons.append([
        {"text": "📝 Release notes", "url": release_url},
        {"text": "💻 Source code", "url": repo_url},
    ])
    return message, buttons


def load_state() -> dict[str, dict[str, Any]]:
    if not STATE_PATH.exists():
        return {}
    try:
        value = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        raise RuntimeError("Publisher state file is unreadable; refusing to risk duplicate posts.")


def save_state(state: dict[str, dict[str, Any]]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(STATE_PATH)


def main() -> int:
    if not BOT_TOKEN:
        print("ERROR: TELEGRAM_BOT_TOKEN secret is not configured.", file=sys.stderr)
        return 2
    if not GITHUB_TOKEN:
        print("ERROR: GitHub Actions GITHUB_TOKEN is unavailable.", file=sys.stderr)
        return 2

    state = load_state()
    first_run = not state
    repositories = list_public_repositories()
    print(f"Found {len(repositories)} public, non-fork repositories for {OWNER}.")

    posted = 0
    discovered = 0
    for repo in repositories:
        full_name = repo["full_name"]
        release = latest_release(full_name)
        previous = state.get(full_name)

        if release is None:
            if previous is None:
                state[full_name] = {"tag_name": None, "release_id": None}
                discovered += 1
            continue

        tag = str(release.get("tag_name"))
        release_id = release.get("id")

        # On the first run, record current releases without flooding the channel
        # with old announcements. New releases will be posted from the next run.
        if previous is None:
            state[full_name] = {"tag_name": tag, "release_id": release_id}
            discovered += 1
            continue

        if previous.get("tag_name") == tag and previous.get("release_id") == release_id:
            continue

        message, buttons = build_announcement(repo, release)
        send_telegram_message(message, buttons)
        state[full_name] = {"tag_name": tag, "release_id": release_id}
        posted += 1
        print(f"Published {full_name}@{tag}")
        time.sleep(1.2)

    save_state(state)
    print(f"Done. New posts: {posted}; repositories initialized: {discovered}; first run: {first_run}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
