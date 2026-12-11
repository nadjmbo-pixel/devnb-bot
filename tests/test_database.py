from __future__ import annotations

from pathlib import Path

from bot.database import Database
from bot.services.backup import BackupService


async def test_upsert_creates_then_updates(users) -> None:
    row, is_new = await users.upsert(500, "alice", "Alice", "A", "en")
    assert is_new is True
    assert row["tg_id"] == 500
    assert row["language"] == "ar"  # default language wins for non-Arabic clients

    row2, is_new2 = await users.upsert(500, "alice2", "Alice", "B", "en")
    assert is_new2 is False
    assert row2["username"] == "alice2"
    assert row2["last_name"] == "B"
    assert await users.count() == 1


async def test_upsert_arabic_client_gets_arabic(users) -> None:
    row, _ = await users.upsert(501, None, "محمد", None, "ar-EG")
    assert row["language"] == "ar"


async def test_selected_language_is_preserved(users) -> None:
    await users.upsert(502, None, "User", None, "en")
    await users.set_language(502, "en")
    row, is_new = await users.upsert(502, None, "User", None, "ar")
    assert is_new is False
    assert row["language"] == "en"


async def test_counts_messages_and_bans(users) -> None:
    await users.upsert(600, None, "A", None)
    await users.upsert(601, None, "B", None)
    await users.increment_messages(600)
    await users.increment_messages(600)
    await users.set_banned(601, True)

    assert await users.count() == 2
    assert await users.count_banned() == 1
    assert await users.total_messages() == 2
    assert await users.broadcast_recipients() == [600]
    assert await users.count_broadcast_recipients() == 1

    await users.set_notifications(600, False)
    assert await users.broadcast_recipients() == []


async def test_search_and_pagination(users) -> None:
    for index in range(12):
        await users.upsert(700 + index, f"user{index}", f"Name{index}", None)
    page = await users.list_users(offset=0, limit=10)
    assert len(page) == 10
    found = await users.list_users(query="user11")
    assert len(found) == 1
    assert await users.count_search("Name3") == 1


async def test_delete(users) -> None:
    await users.upsert(800, None, "Temp", None)
    await users.delete(800)
    assert await users.get(800) is None


async def test_features_seed_and_toggle(features) -> None:
    rows = await features.all()
    assert len(rows) >= 4
    assert await features.is_enabled("chat_enabled") is True
    assert await features.toggle("chat_enabled") is False
    assert await features.is_enabled("chat_enabled") is False
    await features.set("chat_enabled", True)
    assert await features.is_enabled("chat_enabled") is True
    assert await features.is_enabled("does_not_exist", default=False) is False


async def test_events_log_and_filter(events) -> None:
    await events.log("INFO", "test", "hello", 1)
    await events.log("ERROR", "test", "boom", 2)
    await events.log("WARNING", "test", "careful", 3)

    rows = await events.recent(10, ["ERROR"])
    assert len(rows) == 1
    assert rows[0]["message"] == "boom"
    assert await events.count(["ERROR", "WARNING"]) == 2
    assert await events.count() == 3


async def test_broadcast_history(broadcasts) -> None:
    bid = await broadcasts.create(111, "hello users")
    await broadcasts.finish(bid, sent=5, failed=1)
    rows = await broadcasts.recent(5)
    assert rows[0]["id"] == bid
    assert rows[0]["sent"] == 5
    assert rows[0]["failed"] == 1
    assert rows[0]["status"] == "done"


async def test_migrations_are_idempotent(db: Database) -> None:
    await db.initialize()
    await db.initialize()
    version = await db.scalar("PRAGMA user_version")
    assert version >= 1


async def test_backup_service_creates_and_prunes(tmp_path: Path, db: Database) -> None:
    service = BackupService(db, tmp_path / "backups", keep=2)
    await db.execute(
        "INSERT INTO users (tg_id, language, created_at, last_seen_at) VALUES (1, 'ar', 'x', 'x')"
    )
    first = await service.create("one")
    assert first.exists()
    await service.create("two")
    third = await service.create("three")
    files = await service.list_backups()
    assert len(files) == 2
    assert third in files

    # The backup is a real SQLite database that still contains the user.
    import sqlite3

    with sqlite3.connect(third) as conn:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 1
