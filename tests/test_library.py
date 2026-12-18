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


async def test_smart_analyzer(db) -> None:
    from bot.library.ai import analyze, local_analyze, match_catalog

    # Known book from the catalog -> real author + real description.
    info = local_analyze("موسم الهجرة إلى الشمال - الطيب صالح.pdf")
    assert info["author"] == "الطيب صالح"
    assert "مصطفى سعيد" in info["description"]
    assert info["source"] == "knowledge_base"
    assert match_catalog("ثلاثية غرناطة رضوى عاشور") is not None

    # Unknown book -> sensible fallback without AI key.
    unknown = await analyze("كتاب عشوائي مهم.pdf")
    assert unknown["title"]
    assert unknown["author"]


async def test_processed_callback_no_import_error(db) -> None:
    """Regression: the upload-process callback must build its keyboard."""
    from types import SimpleNamespace
    from bot.handlers.library import library_callback
    from bot.database import UploadInboxRepository

    inbox = UploadInboxRepository(db)
    await inbox.add(file_id="f1", file_type="document", file_name="test.pdf")
    repo = BookRepository(db)
    await seed_catalog(repo)

    class Q:
        def __init__(self):
            self.data = "bk:process"
            self.answers = []
            self.edits = []
            self.message = SimpleNamespace(chat_id=999)

        async def answer(self, text=None, show_alert=False):
            self.answers.append(text)

        async def edit_message_text(self, text, **kwargs):
            self.edits.append(text)

    query = Q()
    update = SimpleNamespace(effective_user=SimpleNamespace(id=111), callback_query=query, effective_message=query.message)
    context = SimpleNamespace(
        bot_data={
            "config": SimpleNamespace(is_admin=lambda uid: uid == 111),
            "books": repo,
            "upload_inbox": inbox,
        },
        user_data={"lang": "ar"},
    )
    await library_callback(update, context)
    assert query.answers and query.edits
    assert await inbox.count_pending() == 0


async def test_upload_processor(db) -> None:
    from bot.database import UploadInboxRepository
    from bot.library.processor import process_inbox, clean_filename, guess_author, guess_category

    inbox = UploadInboxRepository(db)
    books = BookRepository(db)
    await inbox.add(file_id="f1", file_type="document", file_name="ثلاثية غرناطة - رضوى عاشور.pdf")
    await inbox.add(file_id="f2", file_type="document", file_name="الفيل الأزرق.pdf")
    assert await inbox.count_pending() == 2

    assert clean_filename("١٢٣_موسم-الهجرة-إلى-الشمال.pdf") == "موسم الهجرة إلى الشمال"
    assert guess_author("كتاب لنجيب محفوظ") == "نجيب محفوظ"
    assert guess_category("الجريمة والعقاب") == "غموض وجريمة"

    processed = await process_inbox(inbox, books)
    assert processed == 2
    assert await inbox.count_pending() == 0
    assert await books.count() == 2
    rows = await books.all()
    titles = {r["title"] for r in rows}
    assert any("غرناطة" in t for t in titles)
    assert any("الأزرق" in t for t in titles)
    assert all(r["file_id"] for r in rows)
