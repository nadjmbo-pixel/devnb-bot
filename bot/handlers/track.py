"""Middleware-style handler: registers users, enforces bans and maintenance."""

from __future__ import annotations

import logging

from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ApplicationHandlerStop, ContextTypes

from bot.services.i18n import t
from bot.utils.telegram_ui import get_lang

logger = logging.getLogger(__name__)


async def track_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None or user.is_bot:
        return
    # This bot is private-chat only; stay silent in groups and channels.
    if update.effective_chat is not None and update.effective_chat.type != ChatType.PRIVATE:
        return

    config = context.bot_data["config"]
    users = context.bot_data["users"]
    events = context.bot_data["events"]
    features = context.bot_data["features"]

    row, is_new = await users.upsert(
        tg_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        language_code=user.language_code,
    )
    if context.user_data is not None:
        context.user_data["lang"] = row["language"]

    if is_new:
        await events.log("INFO", "user", f"New user: {user.id}", user.id)

    if update.message is not None:
        await users.increment_messages(user.id)

    lang = get_lang(context, update)

    if row["is_banned"]:
        if update.callback_query is not None:
            try:
                await update.callback_query.answer(t(lang, "banned"), show_alert=True)
            except Exception:
                pass
        elif update.effective_message is not None:
            await update.effective_message.reply_text(t(lang, "banned"))
        raise ApplicationHandlerStop

    if await features.is_enabled("maintenance_mode", False) and not config.is_admin(user.id):
        if update.callback_query is not None:
            try:
                await update.callback_query.answer(t(lang, "maintenance"), show_alert=True)
            except Exception:
                pass
        elif update.effective_message is not None:
            await update.effective_message.reply_text(t(lang, "maintenance"))
        raise ApplicationHandlerStop
