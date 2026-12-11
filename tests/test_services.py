from __future__ import annotations

from datetime import timedelta

from bot.database import Database
from bot.services.broadcast import BroadcastService
from bot.services.i18n import t
from bot.services.logs import tail_file
from bot.services.stats import StatsService
from bot.utils.formatting import utcnow


class FakeBot:
    def __init__(self) -> None:
        self.user_messages: list[tuple[int, str]] = []
        self.admin_messages: list[tuple[int, str]] = []

    async def send_message(self, chat_id: int, text: str, **_kwargs) -> None:
        if chat_id == 999:
            self.admin_messages.append((chat_id, text))
        else:
            self.user_messages.append((chat_id, text))


async def test_stats_dashboard(users, events, features, settings) -> None:
    await users.upsert(1, "a", "A", None)
    await users.upsert(2, "b", "B", None)
    await users.increment_messages(1, 3)
    await events.log("ERROR", "test", "boom")

    service = StatsService(
        users,
        events,
        features,
        settings.db_path,
        started_at=utcnow() - timedelta(seconds=30),
        timezone_name="UTC",
    )
    data = await service.dashboard()
    assert data["users"] == 2
    assert data["new_today"] == 2
    assert data["messages"] == 3
    assert data["errors"] == 1
    assert data["db_size"] > 0
    assert data["uptime"] >= 30
    assert len(data["features"]) >= 4


async def test_tail_file(tmp_path, settings) -> None:
    path = tmp_path / "test.log"
    path.write_text("\n".join(f"line {i}" for i in range(100)), encoding="utf-8")
    tail = await tail_file(path, 5)
    assert tail.splitlines() == [f"line {i}" for i in range(95, 100)]
    assert await tail_file(tmp_path / "missing.log", 5) == ""


async def test_broadcast_service(users, events, broadcasts, db: Database) -> None:
    await users.upsert(1, "a", "A", None)
    await users.upsert(2, "b", "B", None)
    await users.upsert(3, "c", "C", None)
    await users.set_banned(2, True)

    bot = FakeBot()
    service = BroadcastService(bot, users, events, broadcasts, delay=0)
    broadcast_id = await broadcasts.create(999, "hello")
    await service.run(999, "hello", broadcast_id, lang="en")

    assert sorted(chat_id for chat_id, _ in bot.user_messages) == [1, 3]
    assert bot.admin_messages
    assert "Broadcast finished" in bot.admin_messages[0][1]

    row = (await broadcasts.recent(1))[0]
    assert row["id"] == broadcast_id
    assert row["sent"] == 2
    assert row["failed"] == 0
    assert row["status"] == "done"


def test_report_text_translation() -> None:
    assert "Sent" in t("en", "admin_broadcast_report", sent=1, failed=0)
    assert "نجح" in t("ar", "admin_broadcast_report", sent=1, failed=0)
