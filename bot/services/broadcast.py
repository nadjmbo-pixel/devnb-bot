"""Background broadcast delivery to all opted-in users."""

from __future__ import annotations

import asyncio
import logging

from telegram import Bot
from telegram.error import BadRequest, Forbidden, RetryAfter, TelegramError

from bot.database import BroadcastRepository, EventRepository, UserRepository
from bot.services.i18n import t

logger = logging.getLogger(__name__)


class BroadcastService:
    def __init__(
        self,
        bot: Bot,
        users: UserRepository,
        events: EventRepository,
        broadcasts: BroadcastRepository,
        delay: float = 0.05,
    ) -> None:
        self.bot = bot
        self.users = users
        self.events = events
        self.broadcasts = broadcasts
        self.delay = max(0.0, delay)

    async def run(self, admin_id: int, text: str, broadcast_id: int, lang: str = "ar") -> None:
        sent = 0
        failed = 0
        status = "done"
        try:
            recipients = await self.users.broadcast_recipients()
            for chat_id in recipients:
                try:
                    await self.bot.send_message(chat_id=chat_id, text=text)
                    sent += 1
                except RetryAfter as exc:
                    wait = float(getattr(exc, "retry_after", 3)) + 1.0
                    await asyncio.sleep(wait)
                    try:
                        await self.bot.send_message(chat_id=chat_id, text=text)
                        sent += 1
                    except TelegramError:
                        failed += 1
                except (Forbidden, BadRequest):
                    # Blocked bot / deactivated account / invalid text for this user.
                    failed += 1
                except TelegramError:
                    failed += 1
                if self.delay:
                    await asyncio.sleep(self.delay)
        except asyncio.CancelledError:
            status = "cancelled"
            raise
        except Exception as exc:  # never let the background task die silently
            status = "failed"
            logger.exception("Broadcast %s failed", broadcast_id)
            await self.events.log("ERROR", "broadcast", f"Broadcast {broadcast_id}: {exc}", admin_id)
            try:
                await self.bot.send_message(
                    admin_id, t(lang, "admin_broadcast_failed", error=str(exc)[:300])
                )
            except TelegramError:
                pass
        finally:
            try:
                await self.broadcasts.finish(broadcast_id, sent, failed, status)
            except Exception:
                logger.exception("Could not update broadcast %s", broadcast_id)

        await self.events.log(
            "INFO",
            "broadcast",
            f"Broadcast {broadcast_id} finished: sent={sent} failed={failed} status={status}",
            admin_id,
        )
        if status == "done":
            try:
                await self.bot.send_message(
                    admin_id, t(lang, "admin_broadcast_report", sent=sent, failed=failed)
                )
            except TelegramError:
                logger.warning("Could not deliver broadcast report to admin %s", admin_id)
