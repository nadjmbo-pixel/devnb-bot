"""Callback-data constants and factories.

Telegram limits callback_data to 64 bytes. Keep prefixes short.
"""

from __future__ import annotations

MENU_MAIN = "menu:main"
MENU_CHAT = "menu:chat"
MENU_HELP = "menu:help"
MENU_SETTINGS = "menu:settings"
MENU_ABOUT = "menu:about"
MENU_FILE = "menu:file"
MENU_MYID = "menu:myid"
MENU_CLOSE = "menu:close"

SETTINGS_LANG = "settings:lang"
SETTINGS_NOTIF = "settings:notif"
LANG_PREFIX = "lang:"

MEDIA_ECHO = "media:echo"

ADMIN_HOME = "admin:home"
ADMIN_STATS = "admin:stats"
ADMIN_USERS = "admin:users:0"
ADMIN_FEATURES = "admin:features"
ADMIN_ERRORS = "admin:errors"
ADMIN_LOGS = "admin:logs"
ADMIN_BACKUP = "admin:backup"
ADMIN_BROADCASTS = "admin:broadcasts"
ADMIN_BROADCAST = "admin:broadcast"
ADMIN_BROADCAST_SEND = "admin:broadcast:send"
ADMIN_BROADCAST_CANCEL = "admin:broadcast:cancel"

USERS_PAGE_SIZE = 10


def admin_users_page(page: int) -> str:
    return f"admin:users:{max(0, int(page))}"


def admin_user(tg_id: int) -> str:
    return f"admin:user:{int(tg_id)}"


def admin_ban(tg_id: int) -> str:
    return f"admin:ban:{int(tg_id)}"


def admin_unban(tg_id: int) -> str:
    return f"admin:unban:{int(tg_id)}"


def admin_delete(tg_id: int) -> str:
    return f"admin:delete:{int(tg_id)}"


def admin_delete_yes(tg_id: int) -> str:
    return f"admin:delete_yes:{int(tg_id)}"


def admin_toggle(key: str) -> str:
    return f"admin:toggle:{key}"
