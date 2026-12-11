#!/usr/bin/env python3
"""Entry point for the AI Developer Platform Telegram bot."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
import time

from telegram import Bot, Update
from telegram.error import Conflict, InvalidToken

from bot.app import build_application
from bot.config import ConfigError, Settings, get_settings
from bot.database import Database, FeatureRepository
from bot.utils.logger import setup_logging

logger = logging.getLogger("bot.main")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AI Developer Platform Telegram bot",
    )
    parser.add_argument(
        "--init-db",
        action="store_true",
        help="create/upgrade the SQLite database and seed feature flags, then exit",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate config, connect to Telegram with getMe, initialise the DB and exit",
    )
    return parser.parse_args(argv)


async def _init_database(settings: Settings) -> Database:
    db = Database(settings.db_path, settings.backups_dir)
    await db.initialize()
    await FeatureRepository(db).seed()
    return db


def _safe_error(exc: BaseException, token: str) -> str:
    message = f"{type(exc).__name__}: {exc}"
    if token:
        message = message.replace(token, "<TOKEN>")
    return message


async def init_db_command(settings: Settings) -> None:
    await _init_database(settings)
    print(f"Database ready: {settings.db_path}")


async def check_command(settings: Settings) -> bool:
    try:
        async with Bot(settings.bot_token) as bot:
            me = await bot.get_me()
    except InvalidToken:
        print("ERROR: Telegram rejected the bot token. Check TELEGRAM_BOT_TOKEN in .env.")
        return False
    except Exception as exc:  # network, DNS, proxy...
        print(f"ERROR: could not reach Telegram: {_safe_error(exc, settings.bot_token)}")
        return False

    await _init_database(settings)
    print(f"OK: connected as @{me.username} (id={me.id})")
    print(f"Database: {settings.db_path}")
    print(f"Admins configured: {len(settings.admin_ids)}")
    for warning in settings.warnings():
        print(f"WARNING: {warning}")
    return True


def _shutdown_safely(app: object) -> None:
    shutdown = getattr(app, "shutdown", None)
    if shutdown is None:
        return
    try:
        asyncio.run(shutdown())
    except Exception:
        pass


def run_bot(settings: Settings) -> None:
    """Run polling forever, rebuilding the Application after crashes."""
    delay = 5
    while True:
        app = build_application(settings)
        try:
            logger.info("Starting polling...")
            app.run_polling(
                allowed_updates=Update.ALL_TYPES,
                timeout=30,
                poll_interval=1.0,
                drop_pending_updates=False,
                close_loop=True,
            )
            logger.info("Polling stopped cleanly")
            return
        except (KeyboardInterrupt, SystemExit):
            logger.info("Stopped by user signal")
            return
        except InvalidToken:
            logger.error(
                "Telegram rejected the bot token. Update TELEGRAM_BOT_TOKEN in .env "
                "and start again."
            )
            _shutdown_safely(app)
            return
        except Conflict:
            logger.error(
                "Another process is already polling with this token. "
                "Stop it (./stop.sh) or wait. Retrying in 20 seconds."
            )
            _shutdown_safely(app)
            time.sleep(20)
        except Exception:
            logger.exception("Bot crashed. Restarting in %s seconds.", delay)
            _shutdown_safely(app)
            time.sleep(delay)
            delay = min(delay * 2, 300)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        settings = get_settings()
    except ConfigError as exc:
        print(f"Configuration error:\n{exc}", file=sys.stderr)
        return 2

    settings.ensure_dirs()
    setup_logging(settings.log_file, settings.log_level)

    for warning in settings.warnings():
        logger.warning(warning)

    if args.init_db:
        asyncio.run(init_db_command(settings))
        return 0

    try:
        settings.validate()
    except ConfigError as exc:
        logger.error("Configuration error:\n%s", exc)
        print(f"Configuration error:\n{exc}", file=sys.stderr)
        return 2

    if args.check:
        return 0 if asyncio.run(check_command(settings)) else 1

    try:
        run_bot(settings)
    except Exception:
        logger.exception("Fatal error, bot stopped")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
