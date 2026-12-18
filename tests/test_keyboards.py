from __future__ import annotations

from telegram import InlineKeyboardMarkup

from bot.keyboards import (
    admin_broadcast_confirm,
    admin_features_menu,
    admin_menu,
    admin_user_actions,
    admin_users_menu,
    back_to_admin,
    back_to_main,
    delete_confirm,
    file_actions,
    language_menu,
    main_menu,
    settings_menu,
)
from bot.keyboards.inline import broadcast_cancel_keyboard


def _assert_valid(markup: InlineKeyboardMarkup, allow_empty: bool = False) -> None:
    assert isinstance(markup, InlineKeyboardMarkup)
    if allow_empty and not markup.inline_keyboard:
        return
    assert markup.inline_keyboard
    for row in markup.inline_keyboard:
        assert row
        for button in row:
            assert button.text
            assert button.callback_data
            assert len(button.callback_data.encode("utf-8")) <= 64, button.callback_data


def test_all_static_keyboards_are_valid() -> None:
    for lang in ("ar", "en"):
        markups = [
            main_menu(lang, False),
            main_menu(lang, True),
            back_to_main(lang),
            back_to_admin(lang),
            settings_menu(lang, True),
            settings_menu(lang, False),
            language_menu(lang),
            file_actions(lang),
            admin_menu(lang),
            admin_broadcast_confirm(lang),
            broadcast_cancel_keyboard(lang),
            delete_confirm(123456789, lang),
        ]
        for markup in markups:
            _assert_valid(markup, allow_empty=True)


def test_features_menu() -> None:
    features = [
        {"key": "chat_enabled", "enabled": 1, "description": ""},
        {"key": "media_enabled", "enabled": 0, "description": ""},
    ]
    markup = admin_features_menu(features, "ar")
    _assert_valid(markup)
    labels = [button.text for row in markup.inline_keyboard for button in row]
    assert any(label.startswith("✅") for label in labels)
    assert any(label.startswith("❌") for label in labels)


def test_users_menu_with_navigation() -> None:
    users = [
        {"tg_id": 1000 + i, "first_name": f"User{i}", "username": None, "is_banned": i == 0}
        for i in range(10)
    ]
    markup = admin_users_menu(users, page=1, total=25, lang="en")
    _assert_valid(markup)
    flat = [button.callback_data for row in markup.inline_keyboard for button in row]
    assert "admin:users:0" in flat
    assert "admin:users:2" in flat


def test_users_menu_empty() -> None:
    _assert_valid(admin_users_menu([], page=0, total=0, lang="ar"))


def test_user_actions_ban_then_unban() -> None:
    active = {"tg_id": 5, "is_banned": 0}
    banned = {"tg_id": 5, "is_banned": 1}
    active_markup = admin_user_actions(active, "en")
    banned_markup = admin_user_actions(banned, "en")
    _assert_valid(active_markup)
    _assert_valid(banned_markup)
    assert any("Ban" in b.text for row in active_markup.inline_keyboard for b in row)
    assert any("Unban" in b.text for row in banned_markup.inline_keyboard for b in row)
