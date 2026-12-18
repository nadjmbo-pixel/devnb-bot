"""Text message router (admin broadcast input + custom button wizard)."""

from __future__ import annotations

from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.handlers.custom_buttons import handle_button_input
from bot.handlers.library import _repo as books_repo
from bot.handlers.library import _show_book, _show_list
from bot.keyboards import admin_broadcast_confirm, back_to_main
from bot.keyboards import callbacks as cb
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
    user_data = context.user_data

    # Custom button wizard consumes text first (label/text/skip-file steps).
    if is_admin and await handle_button_input(update, context):
        return

    # Admin broadcast input has priority over normal chat replies.
    if is_admin and user_data is not None:
        if user_data.pop("awaiting_broadcast", False):
            await receive_broadcast(update, context)
            return

    # Add new book wizard (admin).
    if is_admin and user_data is not None and user_data.get("awaiting_new_book"):
        from bot.handlers.library import _repo as books_repo

        wizard = user_data["awaiting_new_book"]
        step = wizard["step"]
        info = wizard["data"]
        raw = (message.text or "").strip()
        lang = get_lang(context, update)

        if step == "title":
            if not raw:
                await message.reply_text(t(lang, "lib_new_title"))
                return
            info["title"] = raw
            wizard["step"] = "author"
            await message.reply_text(t(lang, "lib_new_author"))
            return
        if step == "author":
            if not raw:
                await message.reply_text(t(lang, "lib_new_author"))
                return
            info["author"] = raw
            wizard["step"] = "description"
            await message.reply_text(t(lang, "lib_new_description"))
            return
        if step == "description":
            info["description"] = raw
            wizard["step"] = "category"
            from bot.keyboards.library import categories_menu

            await message.reply_text(t(lang, "lib_new_category"), reply_markup=categories_menu(lang))
            return
        if step == "category_done":
            info["category"] = raw
            wizard["step"] = "year"
            await message.reply_text(t(lang, "lib_new_year"))
            return
        if step == "year":
            try:
                info["year"] = int(float(raw))
            except ValueError:
                info["year"] = None
            wizard["step"] = "pages"
            await message.reply_text(t(lang, "lib_new_pages"))
            return
        if step == "pages":
            try:
                info["pages"] = int(float(raw))
            except ValueError:
                info["pages"] = None
            wizard["step"] = "rating"
            await message.reply_text(t(lang, "lib_new_rating"))
            return
        if step == "rating":
            try:
                info["rating"] = float(raw)
            except ValueError:
                info["rating"] = 0
            info["famous"] = 0
            await books_repo(context).upsert(info)
            user_data.pop("awaiting_new_book", None)
            await message.reply_text(
                t(lang, "lib_new_saved", title=escape(info["title"])),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data=cb.LIB_HOME)]]),
            )
            return

    # Book field editing (admin).
    if is_admin and user_data is not None and user_data.get("awaiting_book_edit"):
        book_id, field = user_data.pop("awaiting_book_edit")
        from bot.handlers.library import _repo as books_repo

        repo = books_repo(context)
        raw = (message.text or "").strip()
        value: Any = raw
        if field in ("year", "pages", "rating", "famous"):
            try:
                value = int(float(raw))
            except ValueError:
                await message.reply_text(t(get_lang(context, update), "lib_invalid_number"))
                return
        await repo.update_field(int(book_id), field, value)
        book = await repo.get(int(book_id))
        lang = get_lang(context, update)
        if book is not None:
            from bot.keyboards.library import book_edit_menu

            await message.reply_text(
                t(lang, "lib_field_saved", field=field, value=escape(raw[:100])),
                reply_markup=book_edit_menu(book, lang),
            )
        else:
            await message.reply_text(t(lang, "lib_not_found"))
        return

    # Book search input (any user).
    if user_data is not None and user_data.pop("awaiting_book_search", False):
        query = (message.text or "").strip()
        lang = get_lang(context, update)
        if not query:
            await message.reply_text(t(lang, "lib_search_empty"))
            return
        results = await books_repo(context).search(query)
        if not results:
            await message.reply_text(t(lang, "lib_no_results", query=query))
            return
        await _show_list(
            update,
            context,
            lang,
            results,
            t(lang, "lib_results", query=query, count=len(results)),
            0,
        )
        return

    lang = get_lang(context, update)
    # Intentionally silent: the bot shows nothing on normal messages.
    # Users must press /start to see the (admin-populated) menu.
    return


async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if message is None:
        return
    lang = get_lang(context, update)
    await message.reply_text(t(lang, "unknown_command"), reply_markup=back_to_main(lang))
