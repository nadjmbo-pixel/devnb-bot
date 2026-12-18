"""Developer dashboard handler.

Shows a simple admin dashboard with links to the admin panel sections
and custom buttons management. All callbacks use existing admin handlers
or the custom buttons repository.
"""

from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards import back_to_developer, developer_menu
from bot.keyboards import callbacks as cb
from bot.services.i18n import t
from bot.utils.decorators import admin_only
from bot.utils.telegram_ui import answer_callback, get_lang, show_panel


@admin_only
async def developer_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Open the developer dashboard."""
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None:
        return
    lang = get_lang(context, update)
    await message.reply_text(
        t(lang, "dash_title"),
        reply_markup=developer_menu(lang),
    )


async def developer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle developer dashboard callbacks."""
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    data = query.data or ""
    lang = get_lang(context, update)

    if data == cb.DASH_HOME:
        await show_panel(
            update,
            context,
            t(lang, "dash_title"),
            developer_menu(lang),
        )
        return

    # Delegate custom button management to the custom buttons handler.
    if data == "btn:manage":
        from bot.handlers.custom_buttons import custom_button_command

        await custom_button_command(update, context)
        return

    await answer_callback(update)
