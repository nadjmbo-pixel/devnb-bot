from __future__ import annotations

import pytest

from bot.config import ConfigError, Settings, parse_admin_ids


def test_parse_admin_ids_accepts_commas_and_spaces() -> None:
    assert parse_admin_ids("111, 222;333 444") == frozenset({111, 222, 333, 444})
    assert parse_admin_ids("") == frozenset()


@pytest.mark.parametrize("raw", ["abc", "12x", "-5", "0"])
def test_parse_admin_ids_rejects_invalid(raw: str) -> None:
    with pytest.raises(ConfigError):
        parse_admin_ids(raw)


def test_validate_rejects_placeholder(settings: Settings) -> None:
    bad = Settings(
        bot_token="PUT_YOUR_TOKEN_HERE",
        admin_ids=frozenset(),
        default_language="ar",
        data_dir=settings.data_dir,
        db_path=settings.db_path,
        logs_dir=settings.logs_dir,
        backups_dir=settings.backups_dir,
    )
    with pytest.raises(ConfigError):
        bad.validate()


def test_validate_accepts_realistic_settings(settings: Settings) -> None:
    settings.validate()  # must not raise


def test_admin_check(settings: Settings) -> None:
    assert settings.is_admin(111)
    assert not settings.is_admin(222)
    assert not settings.is_admin(None)


def test_warnings_when_no_admins(settings: Settings) -> None:
    no_admin = Settings(
        bot_token=settings.bot_token,
        admin_ids=frozenset(),
        default_language="ar",
        data_dir=settings.data_dir,
        db_path=settings.db_path,
        logs_dir=settings.logs_dir,
        backups_dir=settings.backups_dir,
    )
    assert no_admin.warnings()
    assert not settings.warnings()
