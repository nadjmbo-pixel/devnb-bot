"""Per-user preferences (active project, AI selection)."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class PreferenceRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def get(self, tg_id: int) -> dict[str, Any]:
        row = await self.db.fetchone("SELECT * FROM user_prefs WHERE tg_id = ?", (tg_id,))
        return row or {
            "tg_id": tg_id,
            "ai_provider": None,
            "ai_model": None,
            "active_project_id": None,
        }

    async def set_active_project(self, tg_id: int, project_id: int | None) -> None:
        await self.db.execute(
            "INSERT INTO user_prefs (tg_id, active_project_id, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(tg_id) DO UPDATE SET active_project_id = excluded.active_project_id, "
            "updated_at = excluded.updated_at",
            (tg_id, project_id, utcnow_iso()),
        )

    async def active_project_id(self, tg_id: int) -> int | None:
        row = await self.get(tg_id)
        value = row.get("active_project_id")
        return int(value) if value else None

    async def set_ai_selection(
        self, tg_id: int, *, provider: str | None, model: str | None
    ) -> None:
        await self.db.execute(
            "INSERT INTO user_prefs (tg_id, ai_provider, ai_model, updated_at) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(tg_id) DO UPDATE SET ai_provider = excluded.ai_provider, "
            "ai_model = excluded.ai_model, updated_at = excluded.updated_at",
            (tg_id, provider, model, utcnow_iso()),
        )
