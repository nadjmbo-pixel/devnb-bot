"""Inline keyboard layout."""

from __future__ import annotations

import math
from typing import Any, Sequence

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot.keyboards import callbacks as cb
from bot.services.i18n import t
from bot.utils.formatting import truncate


def _button(text: str, callback_data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text, callback_data=callback_data)


def _feature_name(lang: str, key: str) -> str:
    return t(lang, f"feature_{key}")


def main_menu(lang: str, is_admin: bool = False, custom_buttons=None) -> InlineKeyboardMarkup:
    """Main menu — intentionally empty by default.

    Only admin-created custom buttons are shown. The admin adds everything.
    """
    custom_buttons = custom_buttons or []
    rows = [
        [_button(t(lang, "lib_famous"), cb.LIB_HOME)],
    ]
    for button in custom_buttons:
        rows.append([_button(str(button["label"]), cb.btn_view(int(button["id"])))])
    # Only the library button plus admin-created custom buttons are shown.
    return InlineKeyboardMarkup(rows)


def back_to_main(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[ _button(t(lang, "btn_menu"), cb.MENU_MAIN) ]])


def back_to_admin(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[ _button(t(lang, "btn_back"), cb.ADMIN_HOME) ]])


def admin_backup_keyboard(lang: str) -> InlineKeyboardMarkup:
    return back_to_admin(lang)


def settings_menu(lang: str, notifications_enabled: bool) -> InlineKeyboardMarkup:
    notif_label = (
        t(lang, "btn_notifications_on")
        if notifications_enabled
        else t(lang, "btn_notifications_off")
    )
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_language"), cb.SETTINGS_LANG)],
            [_button(notif_label, cb.SETTINGS_NOTIF)],
            [_button(t(lang, "btn_menu"), cb.MENU_MAIN)],
        ]
    )


def language_menu(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button("🇸🇦 العربية", f"{cb.LANG_PREFIX}ar"), _button("🇬🇧 English", f"{cb.LANG_PREFIX}en")],
            [_button(t(lang, "btn_back"), cb.MENU_SETTINGS)],
        ]
    )


def file_actions(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_send_back"), cb.MEDIA_ECHO)],
            [_button(t(lang, "btn_menu"), cb.MENU_MAIN)],
        ]
    )


def admin_menu(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_stats"), cb.ADMIN_STATS), _button(t(lang, "btn_users"), cb.ADMIN_USERS)],
            [
                _button(t(lang, "btn_broadcast"), cb.ADMIN_BROADCAST),
                _button(t(lang, "btn_features"), cb.ADMIN_FEATURES),
            ],
            [_button(t(lang, "btn_errors"), cb.ADMIN_ERRORS), _button(t(lang, "btn_logs"), cb.ADMIN_LOGS)],
            [
                _button(t(lang, "btn_backup"), cb.ADMIN_BACKUP),
                _button(t(lang, "btn_broadcasts"), cb.ADMIN_BROADCASTS),
            ],
            [_button(t(lang, "btn_menu"), cb.MENU_MAIN)],
        ]
    )


def admin_features_menu(features: Sequence[dict[str, Any]], lang: str) -> InlineKeyboardMarkup:
    rows = []
    for feature in features:
        enabled = bool(feature["enabled"])
        icon = "✅" if enabled else "❌"
        label = f"{icon} {_feature_name(lang, feature['key'])}"
        rows.append([_button(truncate(label, 60), cb.admin_toggle(feature["key"]))])
    rows.append([_button(t(lang, "btn_back"), cb.ADMIN_HOME)])
    return InlineKeyboardMarkup(rows)


def _user_display(row: dict[str, Any]) -> str:
    name = row.get("first_name") or row.get("username") or ""
    if name:
        return f"{name} · {row['tg_id']}"
    return str(row["tg_id"])


def admin_users_menu(
    users: Sequence[dict[str, Any]],
    page: int,
    total: int,
    lang: str,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for index in range(0, len(users), 2):
        chunk = users[index : index + 2]
        row = []
        for user in chunk:
            prefix = "🚫 " if user.get("is_banned") else ""
            label = truncate(prefix + _user_display(user), 38)
            row.append(_button(label, cb.admin_user(int(user["tg_id"]))))
        rows.append(row)

    pages = max(1, math.ceil(total / cb.USERS_PAGE_SIZE)) if total else 1
    navigation = []
    if page > 0:
        navigation.append(_button(t(lang, "btn_prev"), cb.admin_users_page(page - 1)))
    navigation.append(_button(f"{page + 1}/{pages}", cb.admin_users_page(page)))
    if page + 1 < pages:
        navigation.append(_button(t(lang, "btn_next"), cb.admin_users_page(page + 1)))
    if navigation:
        rows.append(navigation)
    rows.append([_button(t(lang, "btn_back"), cb.ADMIN_HOME)])
    return InlineKeyboardMarkup(rows)


def admin_user_actions(row: dict[str, Any], lang: str) -> InlineKeyboardMarkup:
    tg_id = int(row["tg_id"])
    if row.get("is_banned"):
        action = _button(t(lang, "btn_unban"), cb.admin_unban(tg_id))
    else:
        action = _button(t(lang, "btn_ban"), cb.admin_ban(tg_id))
    return InlineKeyboardMarkup(
        [
            [action],
            [_button(t(lang, "btn_delete"), cb.admin_delete(tg_id))],
            [_button(t(lang, "btn_back"), cb.admin_users_page(0))],
        ]
    )


def delete_confirm(tg_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_delete"), cb.admin_delete_yes(tg_id))],
            [_button(t(lang, "btn_cancel"), cb.admin_user(tg_id))],
        ]
    )


def admin_broadcast_confirm(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_send"), cb.ADMIN_BROADCAST_SEND)],
            [_button(t(lang, "btn_cancel"), cb.ADMIN_BROADCAST_CANCEL)],
        ]
    )


def broadcast_cancel_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[_button(t(lang, "btn_cancel"), cb.ADMIN_BROADCAST_CANCEL)]]
    )


# ---------------------------------------------------------------------------
# Developer dashboard (uses existing admin callbacks)
# ---------------------------------------------------------------------------
def developer_menu(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_stats"), cb.ADMIN_STATS), _button(t(lang, "btn_users"), cb.ADMIN_USERS)],
            [
                _button(t(lang, "btn_broadcast"), cb.ADMIN_BROADCAST),
                _button(t(lang, "btn_features"), cb.ADMIN_FEATURES),
            ],
            [_button(t(lang, "btn_errors"), cb.ADMIN_ERRORS), _button(t(lang, "btn_logs"), cb.ADMIN_LOGS)],
            [
                _button(t(lang, "btn_backup"), cb.ADMIN_BACKUP),
                _button(t(lang, "btn_broadcasts"), cb.ADMIN_BROADCASTS),
            ],
            [_button(t(lang, "btn_custom_buttons"), "btn:manage")],
            [_button(t(lang, "btn_menu"), cb.MENU_MAIN)],
        ]
    )


def back_to_developer(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[ _button(t(lang, "btn_back_dev"), cb.DASH_HOME) ]])
