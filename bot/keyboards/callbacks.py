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


# ---------------------------------------------------------------------------
# Developer dashboard
# ---------------------------------------------------------------------------
DASH_HOME = "dash:home"

# ---------------------------------------------------------------------------
# Custom buttons (shown in user main menu)
# ---------------------------------------------------------------------------
BTN_ADD = "btn:add"


def btn_view(button_id: int) -> str:
    return f"btn:view:{int(button_id)}"


def btn_edit(button_id: int) -> str:
    return f"btn:edit:{int(button_id)}"


def btn_delete(button_id: int) -> str:
    return f"btn:del:{int(button_id)}"


def btn_view_option(option_id: int) -> str:
    return f"btn:view_opt:{int(option_id)}"


# ---------------------------------------------------------------------------
# Books library
# ---------------------------------------------------------------------------
LIB_HOME = "lib:home"
LIB_ALL = "lib:all"
LIB_FAMOUS = "lib:famous"
LIB_CATS = "lib:cats"
LIB_SEARCH = "lib:search"
LIB_BACK = "lib:back"

BOOK_VIEW = "bk:v:"
BOOK_CAT = "bk:c:"
BOOK_PAGE = "bk:p:"
BOOK_ADD_FILE = "bk:file:"


def book_view(book_id: int) -> str:
    return f"{BOOK_VIEW}{int(book_id)}"


def book_cat(category: str) -> str:
    return f"{BOOK_CAT}{category}"


def book_page(page: int) -> str:
    return f"{BOOK_PAGE}{max(0, int(page))}"


def book_add_file(book_id: int) -> str:
    return f"{BOOK_ADD_FILE}{int(book_id)}"


# Book editing (admin)
BOOK_EDIT = "bk:edit:"
BOOK_SET = "bk:set:"
BOOK_DELETE = "bk:del:"
BOOK_DELETE_YES = "bk:delyes:"
BOOK_CLEAR_FILE = "bk:clrfile:"
BOOK_ADD_NEW = "bk:new"
BOOK_DELETE_ALL = "bk:delall"
BOOK_DELETE_ALL_YES = "bk:delallyes"
BOOK_UPLOAD = "bk:upload"
BOOK_PROCESS = "bk:process"
BOOK_UPLOAD_STATUS = "bk:upstatus"
BOOK_UPLOAD_CLEAR = "bk:upclear"
BOOK_FAMOUS_TOGGLE = "bk:famous:"


def book_edit(book_id: int) -> str:
    return f"{BOOK_EDIT}{int(book_id)}"


def book_set(book_id: int, field: str) -> str:
    return f"{BOOK_SET}{int(book_id)}:{field}"


def book_delete(book_id: int) -> str:
    return f"{BOOK_DELETE}{int(book_id)}"


def book_delete_yes(book_id: int) -> str:
    return f"{BOOK_DELETE_YES}{int(book_id)}"


def book_clear_file(book_id: int) -> str:
    return f"{BOOK_CLEAR_FILE}{int(book_id)}"
