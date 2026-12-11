from __future__ import annotations

from bot.utils.formatting import human_datetime, human_duration, human_size, truncate


def test_human_size() -> None:
    assert human_size(None) == "-"
    assert human_size(500) == "500 B"
    assert human_size(2048) == "2.0 KB"
    assert human_size(5 * 1024 * 1024) == "5.0 MB"


def test_truncate() -> None:
    assert truncate(None) == ""
    assert truncate("abc", 10) == "abc"
    assert len(truncate("abcdefghij", 5)) == 5
    assert truncate("abcdefghij", 5).endswith("…")


def test_human_datetime() -> None:
    assert human_datetime("2026-01-02T03:04:05+00:00") == "2026-01-02 03:04"
    assert human_datetime(None) == "-"
    assert human_datetime("garbage") == "-"


def test_human_duration() -> None:
    assert human_duration(5) == "5s"
    assert human_duration(65) == "1m 5s"
    assert human_duration(3665) == "1h 1m"
    assert human_duration(90000).startswith("1d")
