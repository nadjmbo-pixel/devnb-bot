"""Custom buttons and their options: admin-created menus shown to users."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database


class CustomButtonRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ------------------------------------------------------------------ buttons
    async def all(self) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM custom_buttons ORDER BY position ASC, id ASC"
        )

    async def get(self, button_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone(
            "SELECT * FROM custom_buttons WHERE id = ?", (button_id,)
        )

    async def create(
        self,
        *,
        label: str,
        text: str = "",
        file_id: str | None = None,
        file_type: str | None = None,
        position: int | None = None,
        created_by: int | None = None,
    ) -> dict[str, Any]:
        now = utcnow_iso()
        if position is None:
            row = await self.db.fetchone(
                "SELECT MAX(position) AS max_pos FROM custom_buttons"
            )
            position = int((row or {}).get("max_pos") or 0) + 1
        button_id = await self.db.execute(
            "INSERT INTO custom_buttons (label, text, file_id, file_type, position, created_by, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (label, text, file_id, file_type, int(position), created_by, now, now),
        )
        row = await self.get(int(button_id))
        assert row is not None
        return row

    async def update(
        self,
        button_id: int,
        *,
        label: str | None = None,
        text: str | None = None,
        file_id: str | None = None,
        file_type: str | None = None,
        position: int | None = None,
    ) -> bool:
        row = await self.get(button_id)
        if row is None:
            return False
        fields = []
        values: list[Any] = []
        if label is not None:
            fields.append("label = ?")
            values.append(label)
        if text is not None:
            fields.append("text = ?")
            values.append(text)
        if file_id is not None:
            fields.append("file_id = ?")
            values.append(file_id)
        if file_type is not None:
            fields.append("file_type = ?")
            values.append(file_type)
        if position is not None:
            fields.append("position = ?")
            values.append(int(position))
        if not fields:
            return True
        fields.append("updated_at = ?")
        values.append(utcnow_iso())
        values.append(button_id)
        await self.db.execute(
            f"UPDATE custom_buttons SET {', '.join(fields)} WHERE id = ?",
            tuple(values),
        )
        return True

    async def remove(self, button_id: int) -> bool:
        row = await self.get(button_id)
        if row is None:
            return False
        await self.db.execute("DELETE FROM custom_buttons WHERE id = ?", (button_id,))
        return True

    # --------------------------------------------------------------- options
    async def options_for_button(self, button_id: int) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM button_options WHERE button_id = ? "
            "ORDER BY position ASC, id ASC",
            (button_id,),
        )

    async def get_option(self, option_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone(
            "SELECT * FROM button_options WHERE id = ?", (option_id,)
        )

    async def create_option(
        self,
        *,
        button_id: int,
        label: str,
        text: str = "",
        file_id: str | None = None,
        file_type: str | None = None,
        position: int | None = None,
    ) -> dict[str, Any]:
        now = utcnow_iso()
        if position is None:
            row = await self.db.fetchone(
                "SELECT MAX(position) AS max_pos FROM button_options WHERE button_id = ?",
                (button_id,),
            )
            position = int((row or {}).get("max_pos") or 0) + 1
        option_id = await self.db.execute(
            "INSERT INTO button_options (button_id, label, text, file_id, file_type, position, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (button_id, label, text, file_id, file_type, int(position), now, now),
        )
        row = await self.get_option(int(option_id))
        assert row is not None
        return row

    async def update_option(
        self,
        option_id: int,
        *,
        label: str | None = None,
        text: str | None = None,
        file_id: str | None = None,
        file_type: str | None = None,
        position: int | None = None,
    ) -> bool:
        row = await self.get_option(option_id)
        if row is None:
            return False
        fields = []
        values: list[Any] = []
        if label is not None:
            fields.append("label = ?")
            values.append(label)
        if text is not None:
            fields.append("text = ?")
            values.append(text)
        if file_id is not None:
            fields.append("file_id = ?")
            values.append(file_id)
        if file_type is not None:
            fields.append("file_type = ?")
            values.append(file_type)
        if position is not None:
            fields.append("position = ?")
            values.append(int(position))
        if not fields:
            return True
        fields.append("updated_at = ?")
        values.append(utcnow_iso())
        values.append(option_id)
        await self.db.execute(
            f"UPDATE button_options SET {', '.join(fields)} WHERE id = ?",
            tuple(values),
        )
        return True

    async def remove_option(self, option_id: int) -> bool:
        row = await self.get_option(option_id)
        if row is None:
            return False
        await self.db.execute("DELETE FROM button_options WHERE id = ?", (option_id,))
        return True
