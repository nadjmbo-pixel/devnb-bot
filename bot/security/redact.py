"""Remove credentials from text before it reaches logs or Telegram."""

from __future__ import annotations

import re

_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{30,}\b"), "<TELEGRAM_TOKEN>"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "<API_KEY>"),
    (re.compile(r"\bsk-ant-[A-Za-z0-9_-]{16,}\b"), "<API_KEY>"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "<API_KEY>"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "<API_KEY>"),
    (re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)\S+"), r"\1<REDACTED>"),
    (re.compile(r"(?i)(api[_-]?key\s*[:=]\s*)\S+"), r"\1<REDACTED>"),
    (re.compile(r"(?i)(password\s*[:=]\s*)\S+"), r"\1<REDACTED>"),
)


def redact_secrets(text: str) -> str:
    """Return *text* with common credential shapes replaced.

    This is defence in depth: the bot still must never put secrets in log
    messages in the first place.
    """
    if not text:
        return text
    cleaned = text
    for pattern, replacement in _PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    return cleaned
