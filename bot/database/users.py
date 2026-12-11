"""User repository."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class UserRepository:
    def __init__(self, db: Database, default_language: str = "ar") -> None:
        self.db = db
        self.default_language = default_language

    async def upsert(
        self,
        tg_id: int,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
        language_code: str | None = None,
    ) -> tuple[dict[str, Any], bool]:
        """Insert or refresh a user. Returns (row, is_new)."""
        now = utcnow_iso()
        existing = await self.get(tg_id)
        if existing is not None:
            await self.db.execute(
                "UPDATE users SET username = ?, first_name = ?, last_name = ?, last_seen_at = ? "
                "WHERE tg_id = ?",
                (username, first_name, last_name, now, tg_id),
            )
            existing.update(
                {
                    "username": username,
                    "first_name": first_name,
                    "last_name": last_name,
                    "last_seen_at": now,
                }
            )
            return existing, False

        language = self.default_language
        if language_code and language_code.lower().startswith("ar"):
            language = "ar"
        await self.db.execute(
            "INSERT INTO users (tg_id, username, first_name, last_name, language, "
            "created_at, last_seen_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (tg_id, username, first_name, last_name, language, now, now),
        )
        row = await self.get(tg_id)
        assert row is not None
        return row, True

    async def get(self, tg_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM users WHERE tg_id = ?", (tg_id,))

    async def count(self) -> int:
        return int(await self.db.scalar("SELECT COUNT(*) FROM users") or 0)

    async def count_banned(self) -> int:
        return int(await self.db.scalar("SELECT COUNT(*) FROM users WHERE is_banned = 1") or 0)

    async def count_since(self, iso_timestamp: str) -> int:
        return int(
            await self.db.scalar(
                "SELECT COUNT(*) FROM users WHERE created_at >= ?", (iso_timestamp,)
            )
            or 0
        )

    async def count_active_since(self, iso_timestamp: str) -> int:
        return int(
            await self.db.scalar(
                "SELECT COUNT(*) FROM users WHERE last_seen_at >= ?", (iso_timestamp,)
            )
            or 0
        )

    async def total_messages(self) -> int:
        return int(await self.db.scalar("SELECT COALESCE(SUM(message_count), 0) FROM users") or 0)

    async def increment_messages(self, tg_id: int, amount: int = 1) -> None:
        await self.db.execute(
            "UPDATE users SET message_count = message_count + ?, last_seen_at = ? WHERE tg_id = ?",
            (amount, utcnow_iso(), tg_id),
        )

    async def list_users(self, offset: int = 0, limit: int = 10, query: str = "") -> list[dict[str, Any]]:
        if query:
            like = f"%{query.strip()}%"
            return await self.db.fetchall(
                "SELECT * FROM users WHERE CAST(tg_id AS TEXT) LIKE ? OR username LIKE ? "
                "OR first_name LIKE ? OR last_name LIKE ? "
                "ORDER BY last_seen_at DESC LIMIT ? OFFSET ?",
                (like, like, like, like, limit, offset),
            )
        return await self.db.fetchall(
            "SELECT * FROM users ORDER BY last_seen_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )

    async def count_search(self, query: str = "") -> int:
        if not query:
            return await self.count()
        like = f"%{query.strip()}%"
        return int(
            await self.db.scalar(
                "SELECT COUNT(*) FROM users WHERE CAST(tg_id AS TEXT) LIKE ? OR username LIKE ? "
                "OR first_name LIKE ? OR last_name LIKE ?",
                (like, like, like, like),
            )
            or 0
        )

    async def top_users(self, limit: int = 5) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM users ORDER BY message_count DESC LIMIT ?", (limit,)
        )

    async def set_banned(self, tg_id: int, banned: bool) -> int:
        return await self.db.execute(
            "UPDATE users SET is_banned = ? WHERE tg_id = ?", (1 if banned else 0, tg_id)
        )

    async def set_language(self, tg_id: int, language: str) -> None:
        await self.db.execute("UPDATE users SET language = ? WHERE tg_id = ?", (language, tg_id))

    async def set_notifications(self, tg_id: int, enabled: bool) -> None:
        await self.db.execute(
            "UPDATE users SET notifications = ? WHERE tg_id = ?", (1 if enabled else 0, tg_id)
        )

    async def delete(self, tg_id: int) -> int:
        return await self.db.execute("DELETE FROM users WHERE tg_id = ?", (tg_id,))

    async def broadcast_recipients(self) -> list[int]:
        rows = await self.db.fetchall(
            "SELECT tg_id FROM users WHERE is_banned = 0 AND notifications = 1"
        )
        return [int(row["tg_id"]) for row in rows]

    async def count_broadcast_recipients(self) -> int:
        return int(
            await self.db.scalar(
                "SELECT COUNT(*) FROM users WHERE is_banned = 0 AND notifications = 1"
            )
            or 0
        )
