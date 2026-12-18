""" /start, /help and /myid commands. """

from __future__ import annotations

from html import escape

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import back_to_main, main_menu
from bot.services.i18n import t
from bot.utils.telegram_ui import get_lang, show_panel


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None or update.effective_message is None:
        return
    config = context.bot_data["config"]
    lang = get_lang(context, update)
    name = escape(user.first_name or user.username or "there")
    custom_buttons = await context.bot_data["custom_buttons"].all()
    await update.effective_message.reply_text(
        t(lang, "welcome", name=name),
        reply_markup=main_menu(lang, config.is_admin(user.id), custom_buttons),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return
    lang = get_lang(context, update)
    await update.effective_message.reply_text(
        t(lang, "help_text"),
        reply_markup=back_to_main(lang),
    )


async def myid_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None:
        return
    config = context.bot_data["config"]
    lang = get_lang(context, update)
    hint = (
        t(lang, "myid_admin_hint")
        if config.is_admin(user.id)
        else t(lang, "myid_owner_hint")
    )
    text = f"{t(lang, 'myid_text', id=user.id)}\n\n{hint}"
    await show_panel(update, context, text, back_to_main(lang))
