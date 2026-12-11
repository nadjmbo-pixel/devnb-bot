"""Small Telegram UI helpers used by all handlers."""

from __future__ import annotations

import logging
from typing import Any

from telegram import InlineKeyboardMarkup, Update
from telegram.error import BadRequest
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def show_panel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    keyboard: InlineKeyboardMarkup | None = None,
    answer_text: str | None = None,
) -> None:
    """Edit the current panel message, or send a new one for plain messages."""
    query = update.callback_query
    if query is not None:
        try:
            await query.edit_message_text(text, reply_markup=keyboard)
        except BadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                if query.message is not None:
                    await query.message.reply_text(text, reply_markup=keyboard)
        try:
            await query.answer(text=answer_text)
        except BadRequest:
            pass
        return

    if update.effective_message is not None:
        await update.effective_message.reply_text(text, reply_markup=keyboard)


async def answer_callback(
    update: Update,
    text: str | None = None,
    show_alert: bool = False,
) -> None:
    query = update.callback_query
    if query is None:
        return
    try:
        await query.answer(text=text, show_alert=show_alert)
    except BadRequest:
        pass


def get_lang(context: ContextTypes.DEFAULT_TYPE, update: Update | None = None) -> str:
    """Current user language from user_data, falling back to the default."""
    data: dict[str, Any] = context.user_data or {}
    lang = data.get("lang")
    if lang:
        return str(lang)
    config = context.bot_data.get("config")
    if config is not None:
        return getattr(config, "default_language", "ar")
    return "ar"
