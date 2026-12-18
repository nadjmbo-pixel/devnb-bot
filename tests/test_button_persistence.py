"""Regression tests for button persistence across cloud worker shifts."""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from bot.database import CustomButtonRepository, Database
from bot.database.button_persistence import export_buttons, import_buttons


async def _fresh_repo(db_path: Path) -> tuple[Database, CustomButtonRepository]:
    db = Database(db_path, db_path.parent / "backups")
    await db.initialize()
    return db, CustomButtonRepository(db)


@pytest.mark.asyncio
async def test_export_import_roundtrip_restores_button_with_file(tmp_path: Path):
    db_path = tmp_path / "data" / "bot.db"
    _, repo = await _fresh_repo(db_path)
    button = await repo.create(label="كتب", text="جميع كتب")
    await repo.create_option(
        button_id=int(button["id"]),
        label="المتمرد",
        text="📚 المتمرد",
        file_id="FILE123",
        file_type="document",
    )
    path = tmp_path / "data" / "buttons.json"
    assert await export_buttons(repo, path) == 1

    # Cloud shift: brand-new database, restore from the committed JSON.
    db2, repo2 = await _fresh_repo(tmp_path / "cloud" / "bot.db")
    assert await import_buttons(repo2, path) == 1
    buttons = await repo2.all()
    assert [b["label"] for b in buttons] == ["كتب"]
    options = await repo2.options_for_button(int(buttons[0]["id"]))
    assert options[0]["label"] == "المتمرد"
    assert options[0]["file_id"] == "FILE123"
    assert options[0]["file_type"] == "document"


@pytest.mark.asyncio
async def test_import_never_overwrites_existing_buttons(tmp_path: Path):
    db_path = tmp_path / "data" / "bot.db"
    _, repo = await _fresh_repo(db_path)
    await repo.create(label="موجود")
    path = tmp_path / "buttons.json"
    path.write_text('[{"label": "قديم"}]', encoding="utf-8")

    assert await import_buttons(repo, path) == 0
    assert [b["label"] for b in await repo.all()] == ["موجود"]


@pytest.mark.asyncio
async def test_sync_loop_flushes_buttons_while_running(tmp_path: Path, monkeypatch):
    from bot import app as app_module

    db_path = tmp_path / "data" / "bot.db"
    _, repo = await _fresh_repo(db_path)
    await repo.create(label="كتب")
    path = tmp_path / "data" / "buttons.json"

    calls = 0

    async def fake_sleep(_seconds: float) -> None:
        nonlocal calls
        calls += 1
        if calls > 1:
            raise asyncio.CancelledError

    monkeypatch.setattr(app_module.asyncio, "sleep", fake_sleep)
    fake_app = SimpleNamespace(
        bot_data={
            "config": SimpleNamespace(data_dir=tmp_path / "data"),
            "custom_buttons": repo,
        }
    )
    with pytest.raises(asyncio.CancelledError):
        await app_module._sync_buttons_loop(fake_app)

    assert path.exists()
    assert "كتب" in path.read_text(encoding="utf-8")
