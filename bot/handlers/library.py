"""Library handlers: browse, search and read the novel collection."""

from __future__ import annotations

from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.keyboards import callbacks as cb
from bot.keyboards.library import (
    book_delete_confirm,
    book_detail_menu,
    book_edit_menu,
    books_list_menu,
    categories_menu,
    delete_all_confirm,
    library_menu,
)
from bot.library.service import book_brief, book_card
from bot.services.i18n import t
from bot.utils.decorators import admin_only
from bot.utils.telegram_ui import answer_callback, get_lang, show_panel

PAGE_SIZE = 10


def _repo(context: ContextTypes.DEFAULT_TYPE) -> Any:
    return context.bot_data["books"]


async def library_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None:
        return
    lang = get_lang(context, update)
    config = context.bot_data["config"]
    total = await _repo(context).count()
    await message.reply_text(
        t(lang, "lib_title", count=total),
        reply_markup=library_menu(lang, config.is_admin(user.id)),
    )


async def _show_list(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    lang: str,
    books: list[dict[str, Any]],
    title: str,
    page: int,
) -> None:
    is_admin = False
    user = update.effective_user
    if user is not None:
        is_admin = context.bot_data["config"].is_admin(user.id)
    total_pages = max(1, (len(books) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(max(0, page), total_pages - 1)
    chunk = books[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]
    text = f"{title}\n\n" + "\n".join(
        book_brief(b, page * PAGE_SIZE + i + 1) for i, b in enumerate(chunk)
    )
    text += f"\n\n{t(lang, 'lib_page', page=page + 1, pages=total_pages)}"
    await show_panel(
        update,
        context,
        text,
        books_list_menu(chunk, lang, page, total_pages),
    )


async def _show_book(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str, book_id: int
) -> None:
    book = await _repo(context).get(book_id)
    if book is None:
        await answer_callback(update, t(lang, "lib_not_found"), show_alert=True)
        return
    is_admin = False
    user = update.effective_user
    if user is not None:
        is_admin = context.bot_data["config"].is_admin(user.id)

    # Send cover as a photo when available.
    if book.get("cover_url"):
        try:
            message = update.effective_message
            if message is not None:
                await message.reply_photo(photo=book["cover_url"], caption=book_card(book, lang)[:1000])
        except Exception:
            pass

    # If a file is attached, send it with the caption.
    if book.get("file_id"):
        try:
            message = update.effective_message
            if message is not None:
                if book.get("file_type") == "photo":
                    await message.reply_photo(photo=book["file_id"], caption=book_card(book, lang)[:1000])
                else:
                    await message.reply_document(document=book["file_id"], caption=book_card(book, lang)[:1000])
        except Exception:
            pass

    text = book_card(book, lang)
    if book.get("read_url"):
        text += f"\n\n🔗 {book['read_url']}"
    await show_panel(update, context, text, book_detail_menu(book, lang, is_admin))


async def library_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    data = query.data or ""
    lang = get_lang(context, update)
    repo = _repo(context)

    if data == cb.LIB_HOME:
        user = update.effective_user
        is_admin = bool(user and context.bot_data["config"].is_admin(user.id))
        total = await repo.count()
        await show_panel(
            update,
            context,
            t(lang, "lib_title", count=total),
            library_menu(lang, is_admin),
        )
        return

    if data == cb.LIB_FAMOUS:
        books = await repo.famous(20)
        await _show_list(update, context, lang, books, t(lang, "lib_famous"), 0)
        return

    if data == cb.LIB_CATS:
        await show_panel(update, context, t(lang, "lib_choose_category"), categories_menu(lang))
        return

    if data == cb.LIB_ALL:
        books = await repo.all()
        await _show_list(update, context, lang, books, t(lang, "lib_all"), 0)
        return

    if data == cb.LIB_SEARCH:
        await show_panel(update, context, t(lang, "lib_search_prompt"), InlineKeyboardMarkup([]))
        await answer_callback(update, t(lang, "lib_search_prompt"))
        # Set a flag for the text router
        if context.user_data is not None:
            context.user_data["awaiting_book_search"] = True
        return

    if data.startswith(cb.BOOK_CAT):
        category = data[len(cb.BOOK_CAT) :]
        books = await repo.by_category(category)
        await _show_list(update, context, lang, books, f"📂 {category}", 0)
        return

    if data.startswith(cb.BOOK_PAGE):
        page = int(data[len(cb.BOOK_PAGE) :])
        books = await repo.all()
        await _show_list(update, context, lang, books, t(lang, "lib_all"), page)
        return

    if data.startswith(cb.BOOK_VIEW):
        await _show_book(update, context, lang, int(data[len(cb.BOOK_VIEW) :]))
        return

    if data.startswith(cb.BOOK_ADD_FILE):
        book_id = int(data[len(cb.BOOK_ADD_FILE) :])
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        if context.user_data is not None:
            context.user_data["awaiting_book_file"] = book_id
        await show_panel(update, context, t(lang, "lib_send_file_prompt"), InlineKeyboardMarkup([]))
        return

    # ------------------------------------------------------------- admin editing
    if data.startswith(cb.BOOK_EDIT):
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        book_id = int(data[len(cb.BOOK_EDIT) :])
        book = await repo.get(book_id)
        if book is None:
            await answer_callback(update, t(lang, "lib_not_found"), show_alert=True)
            return
        await show_panel(
            update,
            context,
            t(lang, "lib_edit_title_header", title=book["title"]),
            book_edit_menu(book, lang),
        )
        return

    if data.startswith(cb.BOOK_SET):
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        rest = data[len(cb.BOOK_SET) :]
        book_id_str, field = rest.split(":", 1)
        book_id = int(book_id_str)
        if await repo.get(book_id) is None:
            await answer_callback(update, t(lang, "lib_not_found"), show_alert=True)
            return
        if context.user_data is not None:
            context.user_data["awaiting_book_edit"] = (book_id, field)
        await show_panel(update, context, t(lang, "lib_edit_send_value", field=field), InlineKeyboardMarkup([]))
        return

    if data.startswith(cb.BOOK_CLEAR_FILE):
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        book_id = int(data[len(cb.BOOK_CLEAR_FILE) :])
        await repo.clear_file(book_id)
        book = await repo.get(book_id)
        if book:
            await show_panel(
                update,
                context,
                t(lang, "lib_file_cleared"),
                book_edit_menu(book, lang),
            )
        return

    if data.startswith(cb.BOOK_DELETE):
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        book_id = int(data[len(cb.BOOK_DELETE) :])
        book = await repo.get(book_id)
        if book is None:
            await answer_callback(update, t(lang, "lib_not_found"), show_alert=True)
            return
        await show_panel(
            update,
            context,
            t(lang, "lib_delete_confirm", title=book["title"]),
            book_delete_confirm(lang, book_id),
        )
        return

    if data.startswith(cb.BOOK_DELETE_YES):
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        book_id = int(data[len(cb.BOOK_DELETE_YES) :])
        await repo.delete(book_id)
        books = await repo.all()
        await _show_list(update, context, lang, books, t(lang, "lib_all"), 0)
        await answer_callback(update, t(lang, "lib_book_deleted"))
        return

    if data == cb.BOOK_DELETE_ALL:
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        total = await repo.count()
        await show_panel(
            update,
            context,
            t(lang, "lib_delete_all_confirm", count=total),
            delete_all_confirm(lang),
        )
        return

    if data == cb.BOOK_DELETE_ALL_YES:
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        deleted = await repo.delete_all()
        await show_panel(
            update,
            context,
            t(lang, "lib_deleted_all", count=deleted),
            library_menu(lang, True),
        )
        return

    if data == cb.BOOK_UPLOAD:
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        if context.user_data is not None:
            context.user_data["uploading_books"] = True
        count = await context.bot_data["upload_inbox"].count_pending()
        await show_panel(
            update,
            context,
            t(lang, "lib_upload_prompt", count=count),
            InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data=cb.LIB_HOME)]]),
        )
        return

    if data == cb.BOOK_PROCESS:
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        count = await context.bot_data["upload_inbox"].count_pending()
        if not count:
            await answer_callback(update, t(lang, "lib_no_pending"), show_alert=True)
            return
        from bot.library.processor import process_inbox

        processed = await process_inbox(context.bot_data["upload_inbox"], repo)
        await answer_callback(update, t(lang, "lib_processed", count=processed))
        user = update.effective_user
        is_admin = bool(user and context.bot_data["config"].is_admin(user.id))
        total = await repo.count()
        await show_panel(
            update, context, t(lang, "lib_title", count=total), library_menu(lang, is_admin)
        )
        return

    if data == cb.BOOK_ADD_NEW:
        user = update.effective_user
        if not (user and context.bot_data["config"].is_admin(user.id)):
            await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
            return
        if context.user_data is not None:
            context.user_data["awaiting_new_book"] = True
        await show_panel(update, context, t(lang, "lib_new_quick"), InlineKeyboardMarkup([]))
        return

    if data == cb.LIB_BACK:
        user = update.effective_user
        is_admin = bool(user and context.bot_data["config"].is_admin(user.id))
        total = await repo.count()
        await show_panel(
            update, context, t(lang, "lib_title", count=total), library_menu(lang, is_admin)
        )
        return

    await answer_callback(update)
