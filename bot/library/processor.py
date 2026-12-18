"""Auto-analyze uploaded book files into full library cards.

Given the filename, we derive a clean title, author, category, year, pages
and an Arabic description. The admin can then fine-tune from the edit card.
No external AI/API is required — the heuristics run locally and offline.
"""

from __future__ import annotations

import re
from pathlib import Path

from bot.database.books import BookRepository
from bot.database.upload_inbox import UploadInboxRepository
from bot.library.service import CATEGORIES
from bot.library.service import seed_catalog

# Keyword rules per category (ordered by specificity)
CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("روايات جزائرية", ("مستغانمي", "جزائر", "الجزائر", "ابن هشام", "الطاهر", "ميموني")),
    ("تاريخية", ("تاريخ", "غرناطة", "الأندلس", "سقوط", "ملوك", "سيرة", "خماسية", "مدن الملح")),
    ("غموض وجريمة", ("جريمة", "قتل", "بوليسي", "لغز", "غموض", "محقق", "الجريمة والعقاب", "تراب الماس", "الفيل الأزرق")),
    ("فلسفية", ("فلسفة", "فلسفي", "وجود", "عزازيل", "الزمن", "المعنى", "سارتر", "كافكا", "نيتشه")),
    ("فانتازيا", ("فانتازيا", "خيال", "سحر", "أسطورة", "ألف ليلة", "الخيميائي", "مئة عام")),
    ("رومانسية", ("حب", "رومانسي", "عشق", "قلب", "ذات", "راما")),
    ("مترجمة", ("دوستويفسكي", "ماركيز", "كويلو", "فلوبير", "إيكو", "زوسكيند", "ستاندال", "تولستوي")),
]

AUTHOR_HINTS: tuple[tuple[str, str], ...] = (
    ("نجيب محفوظ", "نجيب محفوظ"),
    ("الطيب صالح", "الطيب صالح"),
    ("غسان كنفاني", "غسان كنفاني"),
    ("رضوى عاشور", "رضوى عاشور"),
    ("يوسف زيدان", "يوسف زيدان"),
    ("أحلام مستغانمي", "أحلام مستغانمي"),
    ("سعود السنعوسي", "سعود السنعوسي"),
    ("إلياس خوري", "إلياس خوري"),
    ("عبد الرحمن منيف", "عبد الرحمن منيف"),
    ("أمين معلوف", "أمين معلوف"),
    ("دوستويفسكي", "فيودور دوستويفسكي"),
    ("ماركيز", "غابرييل غارسيا ماركيز"),
    ("كويلو", "باولو كويلو"),
    ("محفوظ", "نجيب محفوظ"),
    ("كنفاني", "غسان كنفاني"),
    ("عاشور", "رضوى عاشور"),
    ("زيدان", "يوسف زيدان"),
    ("مستغانمي", "أحلام مستغانمي"),
    ("السنعوسي", "سعود السنعوسي"),
    ("منيف", "عبد الرحمن منيف"),
    ("معلوف", "أمين معلوف"),
)


def clean_filename(name: str) -> str:
    title = Path(name or "").stem
    title = re.sub(r"[_-]+", " ", title)
    title = re.sub(r"\s+", " ", title).strip()
    title = re.sub(r"^\d+[\s.\-]*", "", title)
    title = re.sub(r"(pdf|epub|ebook|مكتبة|نور|download|www)[\s._-]*", "", title, flags=re.I)
    return title.strip() or "كتاب غير معروف"


def guess_author(text: str) -> str | None:
    for key, author in AUTHOR_HINTS:
        if key in text:
            return author
    return None


def guess_category(text: str) -> str:
    for category, keywords in CATEGORY_RULES:
        if any(k in text for k in keywords):
            return category
    return "روايات أدبية"


def guess_year(text: str) -> int | None:
    match = re.search(r"(19\d{2}|20\d{2})", text)
    return int(match.group(1)) if match else None


def make_description(title: str, author: str, category: str) -> str:
    return (
        f"«{title}» من أعمال {author}. تُصنَّف ضمن {category}. "
        "أُضيفت إلى المكتبة من ملفاتك، ويمكنك تعديل الوصف والتفاصيل من زر «تعديل البطاقة»."
    )


async def process_inbox(
    inbox: UploadInboxRepository, books: BookRepository
) -> int:
    """Process every pending upload into a full library card."""
    pending = await inbox.pending()
    processed = 0
    for item in pending:
        filename = item.get("file_name") or ""
        caption = item.get("caption") or ""
        from bot.library.ai import analyze

        info = await analyze(filename, caption)
        title = info["title"]
        author = info["author"]
        category = info["category"]
        year = info.get("year")
        description = info["description"]
        if not year:
            year = guess_year(f"{filename} {caption}")
        file_id = item["file_id"]
        # Create a book with the file attached.
        book = {
            "title": title,
            "author": author,
            "category": category,
            "year": year,
            "pages": None,
            "rating": info.get("rating", 0),
            "description": description,
            "read_url": info.get("read_url"),
            "cover_url": info.get("cover_url"),
            "famous": 0,
            "sort_order": 9000 + int(item["id"]),
        }
        await books.upsert(book)
        rows = await books.all()
        created = next((b for b in rows if b["title"] == title and b["author"] == author), None)
        if created:
            await books.set_file(
                int(created["id"]), file_id, item.get("file_type") or "document"
            )
        await inbox.mark_processed(int(item["id"]))
        processed += 1
    return processed
