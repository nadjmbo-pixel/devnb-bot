"""Repository for the novels/books library."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class BookRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def count(self) -> int:
        return int(await self.db.scalar("SELECT COUNT(*) FROM books") or 0)

    async def get(self, book_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM books WHERE id = ?", (book_id,))

    async def all(self, limit: int = 200) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM books ORDER BY sort_order ASC, id ASC LIMIT ?", (limit,)
        )

    async def famous(self, limit: int = 20) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM books WHERE famous = 1 ORDER BY sort_order ASC, id ASC LIMIT ?",
            (limit,),
        )

    async def by_category(self, category: str) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM books WHERE category = ? ORDER BY sort_order ASC, id ASC",
            (category,),
        )

    async def categories(self) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT category, COUNT(*) AS total FROM books GROUP BY category "
            "ORDER BY total DESC, category ASC"
        )

    async def search(self, query: str) -> list[dict[str, Any]]:
        like = f"%{query.strip()}%"
        return await self.db.fetchall(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR description LIKE ? "
            "ORDER BY famous DESC, sort_order ASC LIMIT 40",
            (like, like, like),
        )

    async def upsert(self, book: dict[str, Any]) -> None:
        """Insert a book if its title is new; otherwise update its details."""
        now = utcnow_iso()
        row = await self.db.fetchone(
            "SELECT id FROM books WHERE title = ? AND author = ?",
            (book["title"], book["author"]),
        )
        fields = (
            "title = ?, author = ?, category = ?, year = ?, pages = ?, rating = ?, "
            "description = ?, cover_url = ?, read_url = ?, famous = ?, sort_order = ?, "
            "updated_at = ?"
        )
        values = (
            book["title"],
            book["author"],
            book.get("category", "أدبي"),
            book.get("year"),
            book.get("pages"),
            book.get("rating", 0),
            book.get("description", ""),
            book.get("cover_url"),
            book.get("read_url"),
            int(book.get("famous", 0)),
            int(book.get("sort_order", 0)),
            now,
        )
        if row:
            await self.db.execute(
                f"UPDATE books SET {fields} WHERE id = ?", (*values, int(row["id"]))
            )
        else:
            await self.db.execute(
                "INSERT INTO books (title, author, category, year, pages, rating, "
                "description, cover_url, read_url, famous, sort_order, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    book["title"],
                    book["author"],
                    book.get("category", "أدبي"),
                    book.get("year"),
                    book.get("pages"),
                    book.get("rating", 0),
                    book.get("description", ""),
                    book.get("cover_url"),
                    book.get("read_url"),
                    int(book.get("famous", 0)),
                    int(book.get("sort_order", 0)),
                    now,
                    now,
                ),
            )

    async def set_file(self, book_id: int, file_id: str, file_type: str) -> None:
        await self.db.execute(
            "UPDATE books SET file_id = ?, file_type = ?, updated_at = ? WHERE id = ?",
            (file_id, file_type, utcnow_iso(), book_id),
        )

    async def clear_file(self, book_id: int) -> None:
        await self.set_file(book_id, "", "")

    async def update_field(self, book_id: int, field: str, value: Any) -> bool:
        """Update one allowed field of a book. Returns True if it exists."""
        allowed = {
            "title",
            "author",
            "category",
            "year",
            "pages",
            "rating",
            "description",
            "cover_url",
            "read_url",
            "famous",
            "sort_order",
        }
        if field not in allowed:
            return False
        if await self.get(book_id) is None:
            return False
        await self.db.execute(
            f"UPDATE books SET {field} = ?, updated_at = ? WHERE id = ?",
            (value, utcnow_iso(), book_id),
        )
        return True

    async def delete(self, book_id: int) -> bool:
        row = await self.get(book_id)
        if row is None:
            return False
        await self.db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        return True

    async def delete_all(self) -> int:
        count = await self.count()
        if count:
            await self.db.execute("DELETE FROM books")
        return int(count or 0)
