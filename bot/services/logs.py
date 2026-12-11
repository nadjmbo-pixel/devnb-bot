"""Read the tail of the rotating log file for the admin panel."""

from __future__ import annotations

import asyncio
from collections import deque
from pathlib import Path


async def tail_file(path: Path, lines: int = 40) -> str:
    if lines <= 0:
        return ""
    return await asyncio.to_thread(_tail_sync, Path(path), lines)


def _tail_sync(path: Path, lines: int) -> str:
    if not path.exists():
        return ""
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            return "".join(deque(handle, maxlen=lines)).rstrip()
    except OSError:
        return ""
