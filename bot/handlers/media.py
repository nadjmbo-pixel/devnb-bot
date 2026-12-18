"""Receiving photos/documents and sending them back."""

from __future__ import annotations

import logging
from html import escape

from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot.handlers.custom_buttons import handle_button_input
from bot.keyboards import back_to_main, file_actions
from bot.keyboards import callbacks as cb
from bot.keyboards.inline import broadcast_cancel_keyboard
from bot.services.i18n import t
from bot.utils.formatting import human_size, truncate
from bot.utils.telegram_ui import answer_callback, get_lang

logger = logging.getLogger(__name__)


async def _guard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> tuple[bool, str, bool]:
    """Returns (allowed, lang, is_admin)."""
    user = update.effective_user
    message = update.effective_message
    lang = get_lang(context, update)
    if user is None or message is None:
        return False, lang, False
    config = context.bot_data["config"]
    is_admin = config.is_admin(user.id)

    if is_admin and context.user_data is not None and context.user_data.get("awaiting_broadcast"):
        await message.reply_text(
            t(lang, "broadcast_text_only"),
            reply_markup=broadcast_cancel_keyboard(lang),
        )
        return False, lang, is_admin

    features = context.bot_data["features"]
    if not is_admin and not await features.is_enabled("media_enabled", True):
        await message.reply_text(t(lang, "media_disabled"), reply_markup=back_to_main(lang))
        return False, lang, is_admin
    return True, lang, is_admin


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Admin bulk-upload inbox (visible only to the admin who enabled it).
    if context.user_data and context.user_data.get("uploading_books"):
        from bot.database.upload_inbox import UploadInboxRepository
        from bot.services.i18n import t as _t

        user = update.effective_user
        if user and context.bot_data["config"].is_admin(user.id):
            photo = update.effective_message.photo[-1] if update.effective_message and update.effective_message.photo else None
            if photo:
                repo = UploadInboxRepository(context.bot_data["db"])
                await repo.add(
                    file_id=photo.file_id,
                    file_type="photo",
                    file_name="photo.jpg",
                    caption=update.effective_message.caption or "",
                )
                count = await repo.count_pending()
                await update.effective_message.reply_text(_t(get_lang(context, update), "lib_upload_saved", count=count))
        return
    # Book file attachment (admin).
    if context.user_data and context.user_data.get("awaiting_book_file"):
        from bot.handlers.library import _repo as books_repo
        from bot.services.i18n import t as _t

        book_id = context.user_data.pop("awaiting_book_file")
        photo = update.effective_message.photo[-1] if update.effective_message and update.effective_message.photo else None
        if photo:
            await books_repo(context).set_file(book_id, photo.file_id, "photo")
            lang = get_lang(context, update)
            await update.effective_message.reply_text(_t(lang, "lib_file_saved"))
        return
    # Button wizard consumes photos first (file attachment steps).
    if await handle_button_input(update, context):
        return
    allowed, lang, _ = await _guard(update, context)
    if not allowed:
        return
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None or not message.photo:
        return

    photo = message.photo[-1]
    # Intentionally silent — no echo, no menu. Only /start shows the menu.
    return


async def document_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Admin bulk-upload inbox (visible only to the admin who enabled it).
    if context.user_data and context.user_data.get("uploading_books"):
        from bot.database.upload_inbox import UploadInboxRepository
        from bot.services.i18n import t as _t

        user = update.effective_user
        if user and context.bot_data["config"].is_admin(user.id):
            doc = update.effective_message.document if update.effective_message else None
            if doc:
                repo = UploadInboxRepository(context.bot_data["db"])
                await repo.add(
                    file_id=doc.file_id,
                    file_type="document",
                    file_name=doc.file_name or "book.pdf",
                    caption=update.effective_message.caption or "",
                )
                count = await repo.count_pending()
                await update.effective_message.reply_text(_t(get_lang(context, update), "lib_upload_saved", count=count))
        return
    # Book file attachment (admin).
    if context.user_data and context.user_data.get("awaiting_book_file"):
        from bot.handlers.library import _repo as books_repo
        from bot.services.i18n import t as _t

        book_id = context.user_data.pop("awaiting_book_file")
        doc = update.effective_message.document if update.effective_message else None
        if doc:
            await books_repo(context).set_file(book_id, doc.file_id, "document")
            lang = get_lang(context, update)
            await update.effective_message.reply_text(_t(lang, "lib_file_saved"))
        return
    # Button wizard consumes documents first (file attachment steps).
    if await handle_button_input(update, context):
        return
    allowed, lang, _ = await _guard(update, context)
    if not allowed:
        return
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None or message.document is None:
        return

    document = message.document
    # Intentionally silent — no echo, no menu. Only /start shows the menu.
    return


async def media_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    if (query.data or "") != cb.MEDIA_ECHO:
        await answer_callback(update)
        return
    lang = get_lang(context, update)
    data = (context.user_data or {}).get("last_file")
    if not data:
        await answer_callback(update, t(lang, "no_file"), show_alert=True)
        return

    try:
        if data.get("kind") == "photo":
            await context.bot.send_photo(chat_id=query.message.chat_id, photo=data["file_id"])
        else:
            await context.bot.send_document(chat_id=query.message.chat_id, document=data["file_id"])
        await answer_callback(update, t(lang, "file_sent"))
    except TelegramError as exc:
        logger.warning("Could not resend media: %s", exc)
        await context.bot_data["events"].log("WARNING", "media", f"Resend failed: {exc}")
        await answer_callback(update, t(lang, "error_generic"), show_alert=True)
