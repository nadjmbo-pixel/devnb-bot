"""Persist custom buttons to a JSON file so they survive worker restarts."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from .custom_buttons import CustomButtonRepository

logger = logging.getLogger(__name__)


async def export_buttons(repo: CustomButtonRepository, path: Path) -> int:
    """Write all buttons+options to a JSON file. Returns button count."""
    buttons = await repo.all()
    payload: list[dict[str, Any]] = []
    for button in buttons:
        options = await repo.options_for_button(int(button["id"]))
        payload.append(
            {
                "label": button["label"],
                "text": button["text"],
                "file_id": button.get("file_id"),
                "file_type": button.get("file_type"),
                "options": [
                    {
                        "label": o["label"],
                        "text": o["text"],
                        "file_id": o.get("file_id"),
                        "file_type": o.get("file_type"),
                    }
                    for o in options
                ],
            }
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return len(payload)


async def import_buttons(repo: CustomButtonRepository, path: Path) -> int:
    """Import buttons from a JSON file if the registry is empty. Returns count."""
    if not path.exists():
        return 0
    if await repo.all():
        return 0  # never overwrite existing data
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Could not read buttons file: %s", exc)
        return 0
    if not isinstance(payload, list):
        return 0
    count = 0
    for item in payload:
        if not isinstance(item, dict) or not item.get("label"):
            continue
        button = await repo.create(
            label=str(item["label"]),
            text=str(item.get("text") or ""),
            file_id=item.get("file_id"),
            file_type=item.get("file_type"),
        )
        for option in item.get("options") or []:
            if isinstance(option, dict) and option.get("label"):
                await repo.create_option(
                    button_id=int(button["id"]),
                    label=str(option["label"]),
                    text=str(option.get("text") or ""),
                    file_id=option.get("file_id"),
                    file_type=option.get("file_type"),
                )
        count += 1
    return count
