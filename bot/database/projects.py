"""Project registry repository."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class ProjectRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(
        self,
        name: str,
        path: str,
        *,
        description: str = "",
        created_by: int | None = None,
    ) -> dict[str, Any]:
        now = utcnow_iso()
        project_id = await self.db.execute(
            "INSERT INTO projects (name, path, description, created_by, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (name, path, description, created_by, now, now),
        )
        row = await self.get(project_id)
        assert row is not None
        return row

    async def get(self, project_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM projects WHERE id = ?", (project_id,))

    async def get_by_name(self, name: str) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM projects WHERE name = ?", (name,))

    async def get_by_path(self, path: str) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM projects WHERE path = ?", (path,))

    async def all(self) -> list[dict[str, Any]]:
        return await self.db.fetchall("SELECT * FROM projects ORDER BY name COLLATE NOCASE")

    async def count(self) -> int:
        return int(await self.db.scalar("SELECT COUNT(*) FROM projects") or 0)

    async def remove(self, project_id: int) -> int:
        return await self.db.execute("DELETE FROM projects WHERE id = ?", (project_id,))

    async def set_session(self, project_id: int, session_id: str | None) -> None:
        await self.db.execute(
            "UPDATE projects SET opencode_session = ?, updated_at = ? WHERE id = ?",
            (session_id, utcnow_iso(), project_id),
        )

    async def touch(self, project_id: int) -> None:
        await self.db.execute(
            "UPDATE projects SET updated_at = ? WHERE id = ?", (utcnow_iso(), project_id)
        )
