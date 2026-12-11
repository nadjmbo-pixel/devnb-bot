"""Broadcast history repository."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class BroadcastRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(self, admin_id: int, text: str) -> int:
        return await self.db.execute(
            "INSERT INTO broadcasts (admin_id, text, status, created_at) VALUES (?, ?, ?, ?)",
            (admin_id, text[:4000], "running", utcnow_iso()),
        )

    async def finish(
        self,
        broadcast_id: int,
        sent: int,
        failed: int,
        status: str = "done",
    ) -> None:
        await self.db.execute(
            "UPDATE broadcasts SET sent = ?, failed = ?, status = ?, finished_at = ? WHERE id = ?",
            (sent, failed, status, utcnow_iso(), broadcast_id),
        )

    async def recent(self, limit: int = 5) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM broadcasts ORDER BY id DESC LIMIT ?", (limit,)
        )
