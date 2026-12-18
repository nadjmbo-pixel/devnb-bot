"""Book library keyboards."""

from __future__ import annotations

from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot.keyboards import callbacks as cb
from bot.library.service import CATEGORIES
from bot.services.i18n import t
from bot.utils.formatting import truncate


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text, callback_data=data)


def library_menu(lang: str, is_admin: bool) -> InlineKeyboardMarkup:
    rows = [
        [
            _button(t(lang, "lib_famous"), cb.LIB_FAMOUS),
            _button(t(lang, "lib_categories"), cb.LIB_CATS),
        ],
        [
            _button(t(lang, "lib_all"), cb.LIB_ALL),
            _button(t(lang, "lib_search"), cb.LIB_SEARCH),
        ],
    ]
    if is_admin:
        rows.append(
            [
                _button(t(lang, "lib_add_book"), cb.BOOK_ADD_NEW),
                _button(t(lang, "lib_upload_books"), cb.BOOK_UPLOAD),
            ]
        )
        rows.append([_button(t(lang, "lib_process_books"), cb.BOOK_PROCESS)])
        rows.append([_button(t(lang, "lib_delete_all"), cb.BOOK_DELETE_ALL)])
    rows.append([_button(t(lang, "btn_back"), cb.MENU_MAIN)])
    return InlineKeyboardMarkup(rows)


def categories_menu(lang: str) -> InlineKeyboardMarkup:
    rows = []
    for category in CATEGORIES:
        rows.append([_button(category, cb.book_cat(category))])
    rows.append([_button(t(lang, "btn_back"), cb.LIB_HOME)])
    return InlineKeyboardMarkup(rows)


def books_list_menu(books: list[dict[str, Any]], lang: str, page: int, total_pages: int) -> InlineKeyboardMarkup:
    rows = [
        [_button(truncate(f"📖 {b['title']} — {b['author']}", 55), cb.book_view(int(b["id"])))]
        for b in books
    ]
    nav = []
    if page > 0:
        nav.append(_button(t(lang, "btn_prev"), cb.book_page(page - 1)))
    nav.append(_button(f"{page + 1}/{total_pages}", cb.book_page(page)))
    if page + 1 < total_pages:
        nav.append(_button(t(lang, "btn_next"), cb.book_page(page + 1)))
    if nav:
        rows.append(nav)
    rows.append([_button(t(lang, "btn_back"), cb.LIB_HOME)])
    return InlineKeyboardMarkup(rows)


def book_detail_menu(book: dict[str, Any], lang: str, is_admin: bool) -> InlineKeyboardMarkup:
    rows = []
    if book.get("file_id"):
        rows.append([_button(t(lang, "lib_download"), cb.book_view(int(book["id"])))])
    if book.get("read_url"):
        rows.append([_button(t(lang, "lib_read_buy"), cb.book_view(int(book["id"])))])
    if is_admin:
        rows.append([_button(t(lang, "lib_edit_card"), cb.book_edit(int(book["id"])))])
    rows.append([_button(t(lang, "btn_back"), cb.LIB_BACK)])
    return InlineKeyboardMarkup(rows)


def book_edit_menu(book: dict[str, Any], lang: str) -> InlineKeyboardMarkup:
    """Admin editing panel for one book card."""
    bid = int(book["id"])
    rows = [
        [_button(t(lang, "lib_edit_title"), cb.book_set(bid, "title"))],
        [_button(t(lang, "lib_edit_author"), cb.book_set(bid, "author"))],
        [_button(t(lang, "lib_edit_description"), cb.book_set(bid, "description"))],
        [_button(t(lang, "lib_edit_category"), cb.book_set(bid, "category"))],
        [
            _button(t(lang, "lib_edit_year"), cb.book_set(bid, "year")),
            _button(t(lang, "lib_edit_pages"), cb.book_set(bid, "pages")),
        ],
        [
            _button(t(lang, "lib_edit_rating"), cb.book_set(bid, "rating")),
            _button(t(lang, "lib_edit_famous"), cb.book_set(bid, "famous")),
        ],
        [_button(t(lang, "lib_edit_readurl"), cb.book_set(bid, "read_url"))],
        [_button(t(lang, "lib_edit_cover"), cb.book_set(bid, "cover_url"))],
        [_button(t(lang, "lib_attach_file"), cb.book_add_file(bid))],
    ]
    if book.get("file_id"):
        rows.append([_button(t(lang, "lib_clear_file"), cb.book_clear_file(bid))])
    rows.append([_button(t(lang, "lib_delete_book"), cb.book_delete(bid))])
    rows.append([_button(t(lang, "btn_back"), cb.book_view(bid))])
    return InlineKeyboardMarkup(rows)


def book_delete_confirm(lang: str, book_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_confirm"), cb.book_delete_yes(book_id))],
            [_button(t(lang, "btn_cancel"), cb.book_view(book_id))],
        ]
    )


def delete_all_confirm(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [_button(t(lang, "btn_confirm"), cb.BOOK_DELETE_ALL_YES)],
            [_button(t(lang, "btn_cancel"), cb.LIB_HOME)],
        ]
    )
