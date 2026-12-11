"""Event / error log repository."""

from __future__ import annotations

from typing import Any, Sequence

from bot.utils.formatting import utcnow_iso

from .connection import Database


class EventRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def log(
        self,
        level: str,
        category: str,
        message: str,
        user_id: int | None = None,
    ) -> None:
        try:
            await self.db.execute(
                "INSERT INTO events (level, category, message, user_id, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (level.upper(), category[:50], message[:4000], user_id, utcnow_iso()),
            )
        except Exception:  # logging must never crash a handler
            pass

    async def recent(
        self,
        limit: int = 10,
        levels: Sequence[str] | None = None,
    ) -> list[dict[str, Any]]:
        if levels:
            placeholders = ", ".join("?" for _ in levels)
            sql = (
                f"SELECT * FROM events WHERE level IN ({placeholders}) "
                "ORDER BY id DESC LIMIT ?"
            )
            params: list[Any] = [lvl.upper() for lvl in levels] + [limit]
        else:
            sql = "SELECT * FROM events ORDER BY id DESC LIMIT ?"
            params = [limit]
        return await self.db.fetchall(sql, params)

    async def count(self, levels: Sequence[str] | None = None) -> int:
        if levels:
            placeholders = ", ".join("?" for _ in levels)
            return int(
                await self.db.scalar(
                    f"SELECT COUNT(*) FROM events WHERE level IN ({placeholders})",
                    [lvl.upper() for lvl in levels],
                )
                or 0
            )
        return int(await self.db.scalar("SELECT COUNT(*) FROM events") or 0)

    async def purge_older_than(self, iso_timestamp: str) -> int:
        return await self.db.execute(
            "DELETE FROM events WHERE created_at < ?", (iso_timestamp,)
        )
