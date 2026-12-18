"""Settings: language and notification preferences."""

from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from bot.config import SUPPORTED_LANGUAGES
from bot.keyboards import language_menu, settings_menu
from bot.keyboards import callbacks as cb
from bot.services.i18n import language_name, t
from bot.utils.telegram_ui import answer_callback, get_lang, show_panel


async def _notifications_enabled(context: ContextTypes.DEFAULT_TYPE, tg_id: int) -> bool:
    users = context.bot_data["users"]
    row = await users.get(tg_id)
    return bool(row["notifications"]) if row else True


def _settings_text(lang: str, notifications: bool) -> str:
    state = t(lang, "feature_state_on" if notifications else "feature_state_off")
    return t(lang, "settings_title", language=language_name(lang), notif=state)


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None or update.effective_message is None:
        return
    lang = get_lang(context, update)
    notifications = await _notifications_enabled(context, user.id)
    await update.effective_message.reply_text(
        _settings_text(lang, notifications),
        reply_markup=settings_menu(lang, notifications),
    )


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    data = query.data or ""
    user = update.effective_user
    if user is None:
        return
    users = context.bot_data["users"]
    lang = get_lang(context, update)

    if data == cb.MENU_SETTINGS:
        notifications = await _notifications_enabled(context, user.id)
        await show_panel(
            update, context, _settings_text(lang, notifications), settings_menu(lang, notifications)
        )
    elif data == cb.SETTINGS_LANG:
        await show_panel(update, context, t(lang, "choose_language"), language_menu(lang))
    elif data == cb.SETTINGS_NOTIF:
        notifications = not await _notifications_enabled(context, user.id)
        await users.set_notifications(user.id, notifications)
        message_key = "notifications_enabled_msg" if notifications else "notifications_disabled_msg"
        await show_panel(
            update,
            context,
            _settings_text(lang, notifications),
            settings_menu(lang, notifications),
            answer_text=t(lang, message_key),
        )
    elif data.startswith(cb.LANG_PREFIX):
        new_lang = data.split(":", 1)[1]
        if new_lang not in SUPPORTED_LANGUAGES:
            await answer_callback(update, t(lang, "error_generic"), show_alert=True)
            return
        await users.set_language(user.id, new_lang)
        if context.user_data is not None:
            context.user_data["lang"] = new_lang
        notifications = await _notifications_enabled(context, user.id)
        await show_panel(
            update,
            context,
            _settings_text(new_lang, notifications),
            settings_menu(new_lang, notifications),
            answer_text=t(new_lang, "language_set"),
        )
    else:
        await answer_callback(update)
