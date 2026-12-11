from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.config import Settings  # noqa: E402
from bot.database import (  # noqa: E402
    BroadcastRepository,
    Database,
    EventRepository,
    FeatureRepository,
    UserRepository,
)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        bot_token="123456789:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
        admin_ids=frozenset({111}),
        default_language="ar",
        data_dir=tmp_path / "data",
        db_path=tmp_path / "data" / "bot.db",
        logs_dir=tmp_path / "logs",
        backups_dir=tmp_path / "backups",
        log_level="DEBUG",
        timezone="UTC",
        broadcast_delay=0.0,
        backup_keep=3,
        notify_errors=False,
    )


@pytest.fixture
async def db(settings: Settings) -> Database:
    database = Database(settings.db_path, settings.backups_dir)
    await database.initialize()
    yield database
    await database.close()


@pytest.fixture
async def users(db: Database) -> UserRepository:
    return UserRepository(db, default_language="ar")


@pytest.fixture
async def events(db: Database) -> EventRepository:
    return EventRepository(db)


@pytest.fixture
async def features(db: Database) -> FeatureRepository:
    repository = FeatureRepository(db)
    await repository.seed()
    return repository


@pytest.fixture
async def broadcasts(db: Database) -> BroadcastRepository:
    return BroadcastRepository(db)
