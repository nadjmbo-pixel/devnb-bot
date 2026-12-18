"""Library service: seeds the 50-book catalog and formats book cards."""

from __future__ import annotations

from html import escape
from typing import Any

from bot.database.books import BookRepository
from bot.library.catalog import all_books


async def seed_catalog(repo: BookRepository) -> int:
    books = all_books()
    for index, book in enumerate(books):
        item = dict(book)
        item.setdefault("sort_order", index)
        await repo.upsert(item)
    return await repo.count()


def book_card(book: dict[str, Any], lang: str = "ar") -> str:
    from bot.services.i18n import t

    lines = [
        f"📚 <b>{escape(str(book['title']))}</b>",
        f"✍️ {escape(str(book['author']))}",
        f"🏷️ {escape(str(book['category']))}",
    ]
    details = []
    if book.get("year"):
        details.append(f"📅 {int(book['year'])}")
    if book.get("pages"):
        details.append(f"📄 {int(book['pages'])} صفحة")
    if book.get("rating"):
        details.append(f"⭐ {float(book['rating']):.1f}")
    if details:
        lines.append(" · ".join(details))
    lines.append("")
    lines.append(escape(str(book.get("description") or ""))[:1800])
    if not book.get("file_id"):
        lines.append("")
        lines.append(t(lang, "book_no_file"))
    return "\n".join(lines)


def book_brief(book: dict[str, Any], index: int | None = None) -> str:
    prefix = f"{index}. " if index is not None else "• "
    rating = f" ⭐{float(book['rating']):.1f}" if book.get("rating") else ""
    return f"{prefix}<b>{escape(str(book['title']))}</b> — {escape(str(book['author']))}{rating}"


CATEGORIES = (
    "روايات أدبية",
    "تاريخية",
    "رومانسية",
    "غموض وجريمة",
    "فلسفية",
    "فانتازيا",
    "روايات جزائرية",
    "مترجمة",
)
