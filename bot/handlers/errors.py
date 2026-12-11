"""Global error handler: log, persist and notify admins."""

from __future__ import annotations

import logging
import traceback
from html import escape

from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot.services.i18n import t
from bot.utils.formatting import truncate
from bot.utils.telegram_ui import get_lang

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    error = context.error
    if error is None:
        return

    logger.error(
        "Unhandled exception while processing an update",
        exc_info=(type(error), error, error.__traceback__),
    )

    tb = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    user_id = None
    if isinstance(update, Update) and update.effective_user is not None:
        user_id = update.effective_user.id

    try:
        events = context.bot_data.get("events")
        if events is not None:
            await events.log(
                "ERROR",
                "handler",
                f"{type(error).__name__}: {error}\n{tb[-3000:]}",
                user_id,
            )
    except Exception:
        logger.exception("Could not persist error event")

    config = context.bot_data.get("config")
    if config is not None and getattr(config, "notify_errors", False) and config.admin_ids:
        text = (
            "❌ <b>Bot error</b>\n"
            f"<code>{escape(type(error).__name__)}: {escape(truncate(str(error), 250))}</code>\n"
            f"<pre>{escape(truncate(tb, 1200))}</pre>"
        )
        for admin_id in config.admin_ids:
            try:
                await context.bot.send_message(admin_id, text)
            except TelegramError:
                pass

    if isinstance(update, Update):
        lang = get_lang(context)
        try:
            if update.callback_query is not None:
                await update.callback_query.answer(t(lang, "error_generic"), show_alert=True)
            elif update.effective_message is not None:
                await update.effective_message.reply_text(t(lang, "error_generic"))
        except TelegramError:
            pass
