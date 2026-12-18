"""Smart book analyzer.

Uses a built-in knowledge base (the curated 52-book catalog, including real
authors, categories, years and Arabic descriptions) to identify uploaded
books from their filenames. An optional OpenAI-compatible AI provider can be
enabled via env vars for extra help; the local knowledge base always works
offline as a reliable fallback.
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Any

import httpx

from bot.library.catalog import all_books
from bot.library.processor import (
    CATEGORY_RULES,
    clean_filename,
    guess_author,
    guess_category,
    guess_year,
)

logger = logging.getLogger(__name__)


def _normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[أإآ]", "ا", text)
    text = re.sub(r"[ة]", "ه", text)
    text = re.sub(r"[ى]", "ي", text)
    text = re.sub(r"[^ا-ي0-9 ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def match_catalog(text: str) -> dict[str, Any] | None:
    """Find the best matching catalog book and return its known metadata."""
    normalized = _normalize(text)
    best: tuple[int, dict[str, Any]] | None = None
    for book in all_books():
        title_key = _normalize(str(book["title"]))
        author_key = _normalize(str(book["author"]))
        score = 0
        if title_key and title_key in normalized:
            score += 100
        if author_key and author_key in normalized:
            score += 50
        # fall back to word overlap on the title
        if not score:
            words = [w for w in title_key.split() if len(w) >= 4]
            overlap = sum(1 for w in words if w in normalized)
            if overlap >= max(1, len(words) // 2):
                score = 40 + overlap
        if score and (best is None or score > best[0]):
            best = (score, book)
    return best[1] if best else None


def local_analyze(filename: str, caption: str = "") -> dict[str, Any]:
    """Analyze using the built-in knowledge base + heuristics (offline)."""
    text = f"{filename} {caption}"
    title = clean_filename(filename)
    known = match_catalog(text)
    if known:
        author = str(known["author"])
        category = str(known["category"])
        year = known.get("year")
        description = str(known.get("description") or "")
        read_url = known.get("read_url")
        cover_url = known.get("cover_url")
        rating = known.get("rating", 0)
    else:
        author = guess_author(text) or "مؤلف غير محدد"
        category = guess_category(text)
        year = guess_year(text)
        description = (
            f"«{title}» من أعمال {author}. تُصنَّف ضمن {category}. "
            "أُضيفت إلى المكتبة من ملفاتك، ويمكنك تعديل الوصف والتفاصيل من زر «تعديل البطاقة»."
        )
        read_url = None
        cover_url = None
        rating = 0
    return {
        "title": title,
        "author": author,
        "category": category,
        "year": year,
        "description": description,
        "read_url": read_url,
        "cover_url": cover_url,
        "rating": rating,
        "source": "knowledge_base",
    }


async def ai_analyze(filename: str, caption: str = "") -> dict[str, Any] | None:
    """Optionally ask an OpenAI-compatible AI provider, else None.

    Enabled when env AI_API_KEY is set. Uses AI_BASE_URL (default OpenAI) and
    AI_MODEL (default gpt-4o-mini). Returns parsed JSON or None on any failure.
    """
    api_key = (os.getenv("AI_API_KEY") or "").strip()
    if not api_key:
        return None
    base = (os.getenv("AI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
    model = (os.getenv("AI_MODEL") or "gpt-4o-mini").strip()
    prompt = (
        "حلل اسم الملف التالي لكتاب عربي وأعطِ JSON فقط بالمفاتيح: "
        "title, author, category, year, description. "
        'التصنيفات المسموحة: "روايات أدبية","تاريخية","رومانسية","غموض وجريمة","فلسفية","فانتازيا","روايات جزائرية","مترجمة". '
        f'الاسم: "{filename}" | وصف مرفق: "{caption}"'
    )
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 600,
                    "temperature": 0.2,
                },
            )
        if response.status_code >= 400:
            logger.warning("AI analyzer HTTP %s", response.status_code)
            return None
        content = response.json()["choices"][0]["message"]["content"]
        match = re.search(r"\{.*\}", content, flags=re.S)
        if not match:
            return None
        data = json.loads(match.group(0))
        return {
            "title": str(data.get("title") or clean_filename(filename)),
            "author": str(data.get("author") or "مؤلف غير محدد"),
            "category": str(data.get("category") or "روايات أدبية"),
            "year": data.get("year"),
            "description": str(data.get("description") or ""),
            "read_url": None,
            "cover_url": None,
            "rating": 0,
            "source": "ai",
        }
    except Exception as exc:  # noqa: BLE001 - AI is optional
        logger.warning("AI analyzer failed: %s", exc)
        return None


async def analyze(filename: str, caption: str = "") -> dict[str, Any]:
    """Try AI first, fall back to the built-in knowledge base."""
    ai_result = await ai_analyze(filename, caption)
    if ai_result:
        return ai_result
    return local_analyze(filename, caption)
