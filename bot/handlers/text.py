"""Text message router (normal chat + admin broadcast input)."""

from __future__ import annotations

from html import escape

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import admin_broadcast_confirm, back_to_main
from bot.services.i18n import t
from bot.utils.formatting import truncate
from bot.utils.telegram_ui import get_lang

MAX_BROADCAST_LENGTH = 3500


async def receive_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the admin's broadcast text (state set by the admin panel)."""
    message = update.effective_message
    lang = get_lang(context, update)
    if message is None:
        return
    text = message.text or ""
    if not text.strip():
        await message.reply_text(t(lang, "admin_broadcast_empty"))
        return
    if len(text) > MAX_BROADCAST_LENGTH:
        if context.user_data is not None:
            context.user_data["awaiting_broadcast"] = True
        await message.reply_text(t(lang, "admin_broadcast_too_long"))
        return

    if context.user_data is not None:
        context.user_data["broadcast_text"] = text
    count = await context.bot_data["users"].count_broadcast_recipients()
    await message.reply_text(
        t(lang, "admin_broadcast_preview", text=escape(text), count=count),
        reply_markup=admin_broadcast_confirm(lang),
    )


async def text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    message = update.effective_message
    if user is None or message is None:
        return

    config = context.bot_data["config"]
    is_admin = config.is_admin(user.id)

    # Admin broadcast input has priority over normal chat replies.
    if is_admin and context.user_data is not None:
        if context.user_data.pop("awaiting_broadcast", False):
            await receive_broadcast(update, context)
            return

    lang = get_lang(context, update)
    features = context.bot_data["features"]
    if not is_admin and not await features.is_enabled("chat_enabled", True):
        await message.reply_text(t(lang, "chat_disabled"), reply_markup=back_to_main(lang))
        return

    text = message.text or ""
    await message.reply_text(
        t(lang, "echo_received", chars=len(text), text=escape(truncate(text, 400))),
        reply_markup=back_to_main(lang),
    )


async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if message is None:
        return
    lang = get_lang(context, update)
    await message.reply_text(t(lang, "unknown_command"), reply_markup=back_to_main(lang))
