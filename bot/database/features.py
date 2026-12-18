"""Feature flag repository (admin-controlled toggles)."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database

DEFAULT_FEATURES: dict[str, tuple[str, bool]] = {
    "chat_enabled": ("Text chat replies", True),
    "media_enabled": ("Photos and documents", True),
    "broadcasts_enabled": ("Admin broadcasts", True),
    "maintenance_mode": ("Only admins can use the bot", False),
    "ai_enabled": ("AI assistant", True),
    "opencode_enabled": ("OpenCode agent", True),
}


class FeatureRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def seed(self) -> None:
        now = utcnow_iso()
        for key, (description, enabled) in DEFAULT_FEATURES.items():
            await self.db.execute(
                "INSERT OR IGNORE INTO feature_flags (key, enabled, description, updated_at) "
                "VALUES (?, ?, ?, ?)",
                (key, 1 if enabled else 0, description, now),
            )

    async def all(self) -> list[dict[str, Any]]:
        rows = await self.db.fetchall("SELECT * FROM feature_flags ORDER BY key")
        return rows

    async def get(self, key: str) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM feature_flags WHERE key = ?", (key,))

    async def is_enabled(self, key: str, default: bool = True) -> bool:
        row = await self.get(key)
        if row is None:
            return default
        return bool(row["enabled"])

    async def set(self, key: str, enabled: bool) -> None:
        now = utcnow_iso()
        existing = await self.get(key)
        if existing is None:
            description = DEFAULT_FEATURES.get(key, ("", True))[0]
            await self.db.execute(
                "INSERT INTO feature_flags (key, enabled, description, updated_at) "
                "VALUES (?, ?, ?, ?)",
                (key, 1 if enabled else 0, description, now),
            )
        else:
            await self.db.execute(
                "UPDATE feature_flags SET enabled = ?, updated_at = ? WHERE key = ?",
                (1 if enabled else 0, now, key),
            )

    async def toggle(self, key: str, default: bool = True) -> bool:
        new_state = not await self.is_enabled(key, default)
        await self.set(key, new_state)
        return new_state
