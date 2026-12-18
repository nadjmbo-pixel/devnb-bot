"""Repository for the admin upload inbox (bulk book files)."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class UploadInboxRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def add(
        self,
        *,
        file_id: str,
        file_type: str,
        file_name: str = "",
        caption: str = "",
    ) -> int:
        return await self.db.execute(
            "INSERT INTO upload_inbox (file_id, file_type, file_name, caption, processed, created_at) "
            "VALUES (?, ?, ?, ?, 0, ?)",
            (file_id, file_type, file_name, caption, utcnow_iso()),
        )

    async def pending(self) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM upload_inbox WHERE processed = 0 ORDER BY id ASC"
        )

    async def all(self) -> list[dict[str, Any]]:
        return await self.db.fetchall("SELECT * FROM upload_inbox ORDER BY id ASC")

    async def count_pending(self) -> int:
        return int(
            await self.db.scalar("SELECT COUNT(*) FROM upload_inbox WHERE processed = 0")
            or 0
        )

    async def mark_processed(self, item_id: int) -> None:
        await self.db.execute(
            "UPDATE upload_inbox SET processed = 1 WHERE id = ?", (item_id,)
        )

    async def mark_all_processed(self) -> int:
        rows = await self.pending()
        for row in rows:
            await self.db.execute(
                "UPDATE upload_inbox SET processed = 1 WHERE id = ?", (int(row["id"]),)
            )
        return len(rows)

    async def clear(self) -> int:
        count = len(await self.all())
        if count:
            await self.db.execute("DELETE FROM upload_inbox")
        return count
