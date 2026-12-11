"""Access-control decorators."""

from __future__ import annotations

from functools import wraps
from typing import Any, Awaitable, Callable

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.i18n import t
from bot.utils.telegram_ui import get_lang

Handler = Callable[..., Awaitable[Any]]


def admin_only(func: Handler) -> Handler:
    """Allow only Telegram user IDs listed in ADMIN_IDS.

    Unauthorised attempts are logged as security events and never reach the
    wrapped handler.
    """

    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args: Any, **kwargs: Any) -> Any:
        config = context.bot_data.get("config")
        user = update.effective_user
        user_id = user.id if user else None
        if config is None or not config.is_admin(user_id):
            lang = get_lang(context, update)
            events = context.bot_data.get("events")
            if events is not None:
                await events.log(
                    "WARNING",
                    "security",
                    f"Unauthorised admin access attempt by user {user_id}",
                    user_id,
                )
            query = update.callback_query
            if query is not None:
                try:
                    await query.answer(t(lang, "admin_denied"), show_alert=True)
                except Exception:
                    pass
            elif update.effective_message is not None:
                await update.effective_message.reply_text(t(lang, "admin_denied"))
            return None
        return await func(update, context, *args, **kwargs)

    return wrapper
