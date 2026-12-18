"""Tests for the books library."""

from __future__ import annotations

from bot.database import BookRepository
from bot.library import seed_catalog, book_card


async def test_seed_and_browse(db) -> None:
    repo = BookRepository(db)
    count = await seed_catalog(repo)
    assert count >= 50
    assert len(await repo.all()) >= 50
    assert len(await repo.famous(5)) == 5
    assert len(await repo.categories()) >= 6


async def test_search_and_card(db) -> None:
    repo = BookRepository(db)
    await seed_catalog(repo)
    assert len(await repo.search("محفوظ")) >= 5
    assert len(await repo.search("دوستويفسكي")) >= 2
    assert len(await repo.by_category("تاريخية")) >= 5
    book = (await repo.all())[0]
    card = book_card(book)
    assert "📚" in card and book["title"] in card
    assert "✍️" in card


async def test_file_attachment(db) -> None:
    repo = BookRepository(db)
    await seed_catalog(repo)
    book = (await repo.all())[0]
    await repo.set_file(int(book["id"]), "file-id-123", "document")
    refreshed = await repo.get(int(book["id"]))
    assert refreshed["file_id"] == "file-id-123"
    await repo.clear_file(int(book["id"]))
    refreshed = await repo.get(int(book["id"]))
    assert not refreshed["file_id"]


async def test_edit_and_delete(db) -> None:
    repo = BookRepository(db)
    await seed_catalog(repo)
    book = (await repo.all())[0]
    bid = int(book["id"])
    assert await repo.update_field(bid, "title", "عنوان جديد") is True
    assert await repo.update_field(bid, "year", 2020) is True
    refreshed = await repo.get(bid)
    assert refreshed["title"] == "عنوان جديد"
    assert refreshed["year"] == 2020
    assert await repo.update_field(99999, "title", "x") is False
    assert await repo.delete(bid) is True
    assert await repo.get(bid) is None
    assert await repo.delete(bid) is False


async def test_delete_all(db) -> None:
    repo = BookRepository(db)
    await seed_catalog(repo)
    assert await repo.count() >= 50
    deleted = await repo.delete_all()
    assert deleted >= 50
    assert await repo.count() == 0
    assert await repo.delete_all() == 0
