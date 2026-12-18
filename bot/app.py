"""Application factory: wires database, services, keyboards and handlers."""

from __future__ import annotations

import asyncio
import logging
from contextlib import suppress
from datetime import timezone

from telegram import BotCommand, BotCommandScopeChat, BotCommandScopeDefault, Update
from telegram.constants import ParseMode
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    Defaults,
    MessageHandler,
    TypeHandler,
    filters,
)

from bot import __version__
from bot.config import Settings
from bot.database import (
    BookRepository,
    BroadcastRepository,
    UploadInboxRepository,
    CustomButtonRepository,
    Database,
    EventRepository,
    FeatureRepository,
    PreferenceRepository,
    ProjectRepository,
    TaskRepository,
    UserRepository,
)
from bot.database.button_persistence import export_buttons, import_buttons
from bot.handlers.admin import admin_callback, admin_command
from bot.handlers.custom_buttons import custom_button_callback, custom_button_command
from bot.handlers.developer import developer_callback, developer_command
from bot.handlers.errors import error_handler
from bot.handlers.library import library_callback, library_command
from bot.handlers.media import document_handler, media_callback, photo_handler
from bot.handlers.menu import menu_callback
from bot.handlers.settings import settings_callback, settings_command
from bot.handlers.start import help_command, myid_command, start_command
from bot.handlers.text import text_message, unknown_command
from bot.handlers.track import track_user
from bot.library import seed_catalog
from bot.services.backup import BackupService
from bot.services.broadcast import BroadcastService
from bot.services.stats import StatsService
from bot.utils.formatting import utcnow

logger = logging.getLogger(__name__)

DEFAULT_COMMANDS = [
    BotCommand("start", "🏠 القائمة الرئيسية"),
    BotCommand("library", "📚 مكتبة الروايات"),
    BotCommand("help", "📚 Help"),
    BotCommand("settings", "⚙️ Settings"),
    BotCommand("myid", "🆔 Show my Telegram ID"),
]

ADMIN_COMMANDS = [
    BotCommand("admin", "🛠 Admin panel"),
    BotCommand("developer", "🧑‍💻 Developer panel"),
    BotCommand("buttons", "🔘 Custom buttons"),
]


async def _sync_buttons_loop(application: Application) -> None:
    """Export custom buttons every 30s so a hard kill cannot lose them.

    The cloud worker (GitHub Actions / Render) starts with an empty database
    every shift, so data/buttons.json is the only state that travels between
    runs. Exporting only on shutdown loses everything when the job is killed
    by its 6-hour timeout, hence the periodic flush.
    """
    config: Settings = application.bot_data["config"]
    buttons_repo = application.bot_data.get("custom_buttons")
    if buttons_repo is None:
        return
    path = config.data_dir / "buttons.json"
    while True:
        await asyncio.sleep(30)
        try:
            await export_buttons(buttons_repo, path)
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001 - never crash the bot on sync errors
            logger.exception("Could not export custom buttons")


async def post_init(application: Application) -> None:
    """Run after the bot is initialised and before polling starts."""
    config: Settings = application.bot_data["config"]
    db: Database = application.bot_data["db"]
    events: EventRepository = application.bot_data["events"]
    features: FeatureRepository = application.bot_data["features"]

    await db.initialize()
    await features.seed()
    await events.log("INFO", "app", f"Bot started (v{__version__})")

    # Seed the 50-book library catalog (idempotent).
    books_repo = application.bot_data.get("books")
    if books_repo is not None:
        try:
            total = await seed_catalog(books_repo)
            await events.log("INFO", "library", f"Library ready: {total} books")
        except Exception:
            logger.exception("Could not seed book catalog")

    # Restore admin-created buttons from the committed JSON file if the DB is empty.
    buttons_repo = application.bot_data.get("custom_buttons")
    if buttons_repo is not None:
        try:
            path = config.data_dir / "buttons.json"
            restored = await import_buttons(buttons_repo, path)
            if restored:
                await events.log(
                    "INFO", "app", f"Restored {restored} custom button(s) from {path.name}"
                )
        except Exception:  # noqa: BLE001 - never block startup on restore
            logger.exception("Could not restore custom buttons")

    # Keep data/buttons.json fresh while the bot runs (see _sync_buttons_loop).
    application.bot_data["buttons_sync_task"] = asyncio.create_task(
        _sync_buttons_loop(application)
    )

    try:
        await application.bot.set_my_commands(
            DEFAULT_COMMANDS, scope=BotCommandScopeDefault()
        )
    except TelegramError as exc:
        logger.warning("Could not set default bot commands: %s", exc)

    for admin_id in config.admin_ids:
        try:
            await application.bot.set_my_commands(
                [*DEFAULT_COMMANDS, *ADMIN_COMMANDS],
                scope=BotCommandScopeChat(chat_id=admin_id),
            )
        except TelegramError as exc:
            logger.warning("Could not set admin commands for %s: %s", admin_id, exc)

    logger.info(
        "Bot initialised: @%s | admins=%s | db=%s",
        getattr(application.bot, "username", None) or "unknown",
        len(config.admin_ids),
        config.db_path,
    )


async def post_shutdown(application: Application) -> None:
    """Export buttons so the next worker run can restore them."""
    config: Settings = application.bot_data["config"]
    task = application.bot_data.pop("buttons_sync_task", None)
    if task is not None:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    buttons_repo = application.bot_data.get("custom_buttons")
    if buttons_repo is not None:
        try:
            path = config.data_dir / "buttons.json"
            count = await export_buttons(buttons_repo, path)
            logger.info("Exported %s custom button(s) to %s", count, path)
        except Exception:  # noqa: BLE001
            logger.exception("Could not export custom buttons")


def build_application(config: Settings) -> Application:
    """Build a fresh Application (called again automatically after a crash)."""
    db = Database(config.db_path, config.backups_dir)
    users = UserRepository(db, config.default_language)
    events = EventRepository(db)
    features = FeatureRepository(db)
    broadcasts = BroadcastRepository(db)
    custom_buttons = CustomButtonRepository(db)
    books = BookRepository(db)
    upload_inbox = UploadInboxRepository(db)

    app = (
        Application.builder()
        .token(config.bot_token)
        .defaults(Defaults(parse_mode=ParseMode.HTML, tzinfo=timezone.utc))
        # More tolerant network settings for unstable mobile connections.
        .connect_timeout(15.0)
        .read_timeout(20.0)
        .write_timeout(20.0)
        .get_updates_connect_timeout(15.0)
        .get_updates_read_timeout(30.0)
        .build()
    )

    app.bot_data.update(
        {
            "config": config,
            "db": db,
            "users": users,
            "events": events,
            "features": features,
            "broadcasts": broadcasts,
            "custom_buttons": custom_buttons,
            "books": books,
            "upload_inbox": upload_inbox,
            "stats": StatsService(
                users,
                events,
                features,
                config.db_path,
                started_at=utcnow(),
                timezone_name=config.timezone,
            ),
            "backup": BackupService(db, config.backups_dir, keep=config.backup_keep),
            "broadcast_service": BroadcastService(
                app.bot, users, events, broadcasts, delay=config.broadcast_delay
            ),
        }
    )

    private = filters.ChatType.PRIVATE

    # Group -1: user registration, bans and maintenance checks run first.
    app.add_handler(TypeHandler(Update, track_user), group=-1)

    # Commands.
    app.add_handler(CommandHandler("start", start_command, filters=private))
    app.add_handler(CommandHandler("help", help_command, filters=private))
    app.add_handler(CommandHandler("settings", settings_command, filters=private))
    app.add_handler(CommandHandler("myid", myid_command, filters=private))
    app.add_handler(CommandHandler("admin", admin_command, filters=private))
    app.add_handler(CommandHandler("buttons", custom_button_command, filters=private))
    app.add_handler(CommandHandler("developer", developer_command, filters=private))
    app.add_handler(CommandHandler("library", library_command, filters=private))

    # Inline keyboards.
    app.add_handler(CallbackQueryHandler(menu_callback, pattern=r"^menu:"))
    app.add_handler(CallbackQueryHandler(settings_callback, pattern=r"^(settings:|lang:)"))
    app.add_handler(CallbackQueryHandler(media_callback, pattern=r"^media:"))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=r"^admin:"))
    app.add_handler(CallbackQueryHandler(custom_button_callback, pattern=r"^btn:"))
    app.add_handler(CallbackQueryHandler(developer_callback, pattern=r"^dash:"))
    app.add_handler(CallbackQueryHandler(library_callback, pattern=r"^lib:|^bk:"))

    # Media and text.
    app.add_handler(MessageHandler(filters.PHOTO & private, photo_handler))
    app.add_handler(MessageHandler(filters.Document.ALL & private, document_handler))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND & private, text_message)
    )
    app.add_handler(MessageHandler(filters.COMMAND & private, unknown_command))

    app.add_error_handler(error_handler)
    app.post_init = post_init
    app.post_shutdown = post_shutdown
    return app
