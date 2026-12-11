"""Application configuration loaded from environment variables / .env."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load .env from the project root. Real tokens must never live in source code.
load_dotenv(PROJECT_ROOT / ".env")

SUPPORTED_LANGUAGES = ("ar", "en")
TOKEN_RE = re.compile(r"^\d{6,}:[A-Za-z0-9_-]{30,}$")


class ConfigError(RuntimeError):
    """Raised when the configuration is missing or invalid."""


def parse_admin_ids(raw: str) -> frozenset[int]:
    """Parse a comma/space separated list of Telegram user IDs."""
    ids: set[int] = set()
    for part in re.split(r"[\s,;]+", (raw or "").strip()):
        if not part:
            continue
        try:
            value = int(part)
        except ValueError as exc:
            raise ConfigError(
                f"ADMIN_IDS contains an invalid Telegram user ID: {part!r}. "
                "Use numeric IDs only (get yours with /myid in the bot)."
            ) from exc
        if value <= 0:
            raise ConfigError(f"ADMIN_IDS contains an invalid Telegram user ID: {value}")
        ids.add(value)
    return frozenset(ids)


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on", "y"}


def _path_env(name: str, default: Path) -> Path:
    raw = os.getenv(name)
    path = Path(raw).expanduser() if raw else default
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def _env_float(name: str, default: float) -> float:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number, got {raw!r}.") from exc


def _env_int(name: str, default: int) -> int:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer, got {raw!r}.") from exc


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings."""

    bot_token: str
    admin_ids: frozenset[int]
    default_language: str = "ar"
    data_dir: Path = PROJECT_ROOT / "data"
    db_path: Path = PROJECT_ROOT / "data" / "bot.db"
    logs_dir: Path = PROJECT_ROOT / "logs"
    backups_dir: Path = PROJECT_ROOT / "backups"
    log_level: str = "INFO"
    timezone: str = "Asia/Riyadh"
    broadcast_delay: float = 0.05
    backup_keep: int = 10
    notify_errors: bool = True

    @property
    def log_file(self) -> Path:
        return self.logs_dir / "bot.log"

    def is_admin(self, user_id: int | None) -> bool:
        return user_id is not None and user_id in self.admin_ids

    def ensure_dirs(self) -> None:
        for path in (self.data_dir, self.logs_dir, self.backups_dir):
            path.mkdir(parents=True, exist_ok=True)

    def validate(self) -> None:
        problems: list[str] = []
        if not self.bot_token:
            problems.append("TELEGRAM_BOT_TOKEN is missing. Add it to .env.")
        elif "PUT_YOUR" in self.bot_token or self.bot_token.startswith("123456:"):
            problems.append("TELEGRAM_BOT_TOKEN is still the placeholder value from .env.example.")
        elif not TOKEN_RE.match(self.bot_token):
            problems.append(
                "TELEGRAM_BOT_TOKEN does not look like a Telegram bot token. "
                "It must look like 123456789:AA... (copy it from @BotFather)."
            )
        if self.default_language not in SUPPORTED_LANGUAGES:
            problems.append(f"DEFAULT_LANGUAGE must be one of {SUPPORTED_LANGUAGES}.")
        if self.broadcast_delay < 0:
            problems.append("BROADCAST_DELAY must be >= 0.")
        if self.backup_keep < 1:
            problems.append("BACKUP_KEEP must be >= 1.")
        if self.log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            problems.append("LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR or CRITICAL.")
        if problems:
            raise ConfigError("\n".join(f"- {p}" for p in problems))

    def warnings(self) -> list[str]:
        notes: list[str] = []
        if not self.admin_ids:
            notes.append(
                "ADMIN_IDS is empty: the admin panel is disabled. Send /myid to the bot, "
                "then put that number in ADMIN_IDS in .env and restart."
            )
        return notes


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Build settings from the environment (cached for the process lifetime)."""
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_ids = parse_admin_ids(os.getenv("ADMIN_IDS", ""))
    default_language = os.getenv("DEFAULT_LANGUAGE", "ar").strip().lower() or "ar"

    data_dir = _path_env("DATA_DIR", PROJECT_ROOT / "data")

    return Settings(
        bot_token=token,
        admin_ids=admin_ids,
        default_language=default_language,
        data_dir=data_dir,
        db_path=_path_env("DB_PATH", data_dir / "bot.db"),
        logs_dir=_path_env("LOGS_DIR", PROJECT_ROOT / "logs"),
        backups_dir=_path_env("BACKUPS_DIR", PROJECT_ROOT / "backups"),
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper() or "INFO",
        timezone=os.getenv("TIMEZONE", "Asia/Riyadh").strip() or "Asia/Riyadh",
        broadcast_delay=_env_float("BROADCAST_DELAY", 0.05),
        backup_keep=_env_int("BACKUP_KEEP", 10),
        notify_errors=_env_bool("NOTIFY_ERRORS", True),
    )
