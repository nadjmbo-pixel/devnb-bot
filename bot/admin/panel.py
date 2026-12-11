"""Owner-only admin panel."""

from __future__ import annotations

import math
from html import escape
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

from bot.database.features import DEFAULT_FEATURES
from bot.keyboards import (
    admin_broadcast_confirm,
    admin_features_menu,
    admin_menu,
    admin_user_actions,
    admin_users_menu,
    back_to_admin,
    delete_confirm,
)
from bot.keyboards import callbacks as cb
from bot.keyboards.inline import broadcast_cancel_keyboard
from bot.services.i18n import language_name, t
from bot.services.logs import tail_file
from bot.utils.decorators import admin_only
from bot.utils.formatting import human_datetime, human_duration, human_size, truncate
from bot.utils.telegram_ui import answer_callback, get_lang, show_panel


# --------------------------------------------------------------------- helpers
def _display_name(row: dict[str, Any]) -> str:
    name = " ".join(part for part in (row.get("first_name"), row.get("last_name")) if part)
    return name or row.get("username") or str(row.get("tg_id", "?"))


def _features_block(features: list[dict[str, Any]], lang: str) -> str:
    lines = []
    for feature in features:
        enabled = bool(feature["enabled"])
        icon = "✅" if enabled else "❌"
        state = t(lang, "feature_state_on" if enabled else "feature_state_off")
        name = t(lang, "feature_" + str(feature["key"]))
        lines.append(f"{icon} {name}: {state}")
    return "\n".join(lines) or "—"


async def _stats_text(context: ContextTypes.DEFAULT_TYPE, lang: str) -> str:
    data = await context.bot_data["stats"].dashboard()
    return t(
        lang,
        "admin_stats_title",
        users=data["users"],
        new_today=data["new_today"],
        active_today=data["active_today"],
        banned=data["banned"],
        messages=data["messages"],
        errors=data["errors"],
        warnings=data["warnings"],
        db_size=human_size(int(data["db_size"])),
        uptime=human_duration(float(data["uptime"])),
        features=_features_block(list(data["features"]), lang),
    )


def _user_text(row: dict[str, Any], lang: str) -> str:
    name = _display_name(row)
    username = f"@{row['username']}" if row.get("username") else "—"
    return t(
        lang,
        "admin_user_details",
        tg_id=row["tg_id"],
        name=escape(name),
        username=escape(username),
        language=language_name(row.get("language")),
        banned=t(lang, "yes" if row.get("is_banned") else "no"),
        notifications=t(lang, "yes" if row.get("notifications") else "no"),
        messages=row.get("message_count", 0),
        created=human_datetime(row.get("created_at")),
        last_seen=human_datetime(row.get("last_seen_at")),
    )


async def _show_user(update: Update, context: ContextTypes.DEFAULT_TYPE, tg_id: int, lang: str) -> None:
    row = await context.bot_data["users"].get(tg_id)
    if row is None:
        await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
        return
    await show_panel(update, context, _user_text(row, lang), admin_user_actions(row, lang))


async def _show_users(update: Update, context: ContextTypes.DEFAULT_TYPE, page: int, lang: str) -> None:
    users = context.bot_data["users"]
    total = await users.count()
    if total == 0:
        await show_panel(update, context, t(lang, "admin_no_users"), back_to_admin(lang))
        return

    pages = max(1, math.ceil(total / cb.USERS_PAGE_SIZE))
    page = min(max(0, page), pages - 1)
    rows = await users.list_users(offset=page * cb.USERS_PAGE_SIZE, limit=cb.USERS_PAGE_SIZE)
    await show_panel(
        update,
        context,
        t(lang, "admin_users_title", total=total, page=page + 1, pages=pages),
        admin_users_menu(rows, page, total, lang),
    )


async def _features_text(context: ContextTypes.DEFAULT_TYPE, lang: str) -> str:
    features = await context.bot_data["features"].all()
    return f"{t(lang, 'admin_features_title')}\n\n{_features_block(features, lang)}"


def _event_lines(events: list[dict[str, Any]]) -> str:
    lines = []
    for event in events:
        head = (
            f"<b>{human_datetime(event['created_at'])}</b> · {event['level']} · "
            f"{escape(str(event['category']))}"
        )
        if event.get("user_id"):
            head += f" · <code>{event['user_id']}</code>"
        body = escape(truncate(event["message"], 350))
        lines.append(f"{head}\n{body}")
    return "\n\n".join(lines)


async def _errors_text(context: ContextTypes.DEFAULT_TYPE, lang: str) -> str:
    events = await context.bot_data["events"].recent(10, ["ERROR", "WARNING"])
    if not events:
        return t(lang, "admin_empty_errors")
    items = _event_lines(events)[:3800]
    return t(lang, "admin_errors_title", items=items)


async def _logs_text(context: ContextTypes.DEFAULT_TYPE, lang: str) -> str:
    config = context.bot_data["config"]
    logs = await tail_file(config.log_file, lines=40)
    if not logs:
        return t(lang, "admin_empty_logs")
    return t(lang, "admin_logs_title", logs=escape(logs[-3300:]))


async def _broadcasts_text(context: ContextTypes.DEFAULT_TYPE, lang: str) -> str:
    broadcasts = await context.bot_data["broadcasts"].recent(5)
    if not broadcasts:
        return t(lang, "admin_empty_broadcasts")
    lines = [
        t(
            lang,
            "broadcast_history_line",
            id=row["id"],
            status=row["status"],
            sent=row["sent"],
            failed=row["failed"],
            date=human_datetime(row["created_at"]),
        )
        for row in broadcasts
    ]
    return t(lang, "admin_broadcasts_title", items="\n".join(lines))


# -------------------------------------------------------------------- handlers
@admin_only
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return
    lang = get_lang(context, update)
    await update.effective_message.reply_text(t(lang, "admin_title"), reply_markup=admin_menu(lang))


@admin_only
async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    data = query.data or ""
    parts = data.split(":")
    action = parts[1] if len(parts) > 1 else "home"

    config = context.bot_data["config"]
    users = context.bot_data["users"]
    features = context.bot_data["features"]
    events = context.bot_data["events"]
    backups = context.bot_data["backup"]
    admin_id = update.effective_user.id if update.effective_user else 0
    lang = get_lang(context, update)

    # Leaving the broadcast section discards any half-finished broadcast.
    if action != "broadcast" and context.user_data is not None:
        context.user_data.pop("awaiting_broadcast", None)
        context.user_data.pop("broadcast_text", None)

    if action == "home":
        await show_panel(update, context, t(lang, "admin_title"), admin_menu(lang))
        return

    if action == "stats":
        await show_panel(update, context, await _stats_text(context, lang), back_to_admin(lang))
        return

    if action == "users":
        try:
            page = int(parts[2])
        except (IndexError, ValueError):
            page = 0
        await _show_users(update, context, page, lang)
        return

    if action == "user":
        try:
            tg_id = int(parts[2])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        await _show_user(update, context, tg_id, lang)
        return

    if action in {"ban", "unban"}:
        try:
            tg_id = int(parts[2])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        if config.is_admin(tg_id):
            await answer_callback(update, t(lang, "admin_protected_user"), show_alert=True)
            return
        row = await users.get(tg_id)
        if row is None:
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        banned = action == "ban"
        await users.set_banned(tg_id, banned)
        await events.log(
            "INFO", "admin", f"{'Banned' if banned else 'Unbanned'} user {tg_id}", admin_id
        )
        refreshed = await users.get(tg_id)
        if refreshed is None:
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        message_key = "admin_user_banned_msg" if banned else "admin_user_unbanned_msg"
        await show_panel(
            update,
            context,
            _user_text(refreshed, lang),
            admin_user_actions(refreshed, lang),
            answer_text=t(lang, message_key, name=_display_name(refreshed)),
        )
        return

    if action == "delete":
        try:
            tg_id = int(parts[2])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        if config.is_admin(tg_id):
            await answer_callback(update, t(lang, "admin_protected_user"), show_alert=True)
            return
        row = await users.get(tg_id)
        if row is None:
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        await show_panel(
            update,
            context,
            t(lang, "admin_delete_confirm", name=escape(_display_name(row)), tg_id=tg_id),
            delete_confirm(tg_id, lang),
        )
        return

    if action == "delete_yes":
        try:
            tg_id = int(parts[2])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        if config.is_admin(tg_id):
            await answer_callback(update, t(lang, "admin_protected_user"), show_alert=True)
            return
        row = await users.get(tg_id)
        if row is None:
            await answer_callback(update, t(lang, "admin_user_not_found"), show_alert=True)
            return
        # Safety: always back up the database before destructive changes.
        try:
            backup_path = await backups.create(f"pre_user_delete_{tg_id}")
        except Exception as exc:
            await answer_callback(
                update, t(lang, "admin_delete_failed", error=escape(str(exc)[:200])), show_alert=True
            )
            return
        await users.delete(tg_id)
        await events.log(
            "WARNING",
            "admin",
            f"Deleted user {tg_id}; backup={backup_path.name}",
            admin_id,
        )
        await show_panel(
            update, context, t(lang, "admin_user_deleted", tg_id=tg_id), admin_menu(lang)
        )
        return

    if action == "features":
        await show_panel(
            update,
            context,
            await _features_text(context, lang),
            admin_features_menu(await features.all(), lang),
        )
        return

    if action == "toggle":
        key = parts[2] if len(parts) > 2 else ""
        if key not in DEFAULT_FEATURES:
            await answer_callback(update, t(lang, "error_generic"), show_alert=True)
            return
        enabled = await features.toggle(key)
        await events.log(
            "INFO", "admin", f"Feature {key} -> {'on' if enabled else 'off'}", admin_id
        )
        state = t(lang, "feature_state_on" if enabled else "feature_state_off")
        await show_panel(
            update,
            context,
            await _features_text(context, lang),
            admin_features_menu(await features.all(), lang),
            answer_text=t(lang, "admin_feature_toggled", feature=t(lang, f"feature_{key}"), state=state),
        )
        return

    if action == "errors":
        await show_panel(update, context, await _errors_text(context, lang), back_to_admin(lang))
        return

    if action == "logs":
        await show_panel(update, context, await _logs_text(context, lang), back_to_admin(lang))
        return

    if action == "backup":
        try:
            path = await backups.create("manual")
            text = t(
                lang,
                "admin_backup_done",
                name=escape(path.name),
                size=human_size(path.stat().st_size),
                path=escape(str(path)),
            )
        except Exception as exc:
            text = t(lang, "admin_backup_failed", error=escape(str(exc)[:300]))
        await show_panel(update, context, text, back_to_admin(lang))
        return

    if action == "broadcasts":
        await show_panel(update, context, await _broadcasts_text(context, lang), back_to_admin(lang))
        return

    if action == "broadcast":
        sub = parts[2] if len(parts) > 2 else ""
        if sub == "send":
            text = (context.user_data or {}).pop("broadcast_text", None)
            if not text:
                await answer_callback(update, t(lang, "admin_broadcast_empty"), show_alert=True)
                return
            if not await features.is_enabled("broadcasts_enabled", True):
                await answer_callback(update, t(lang, "admin_broadcast_disabled"), show_alert=True)
                return
            recipients = await users.count_broadcast_recipients()
            if recipients == 0:
                await answer_callback(update, t(lang, "no_recipients"), show_alert=True)
                return
            broadcast_id = await context.bot_data["broadcasts"].create(admin_id, text)
            service = context.bot_data["broadcast_service"]
            context.application.create_task(
                service.run(admin_id, text, broadcast_id, lang),
                update=update,
            )
            await events.log(
                "INFO",
                "admin",
                f"Broadcast {broadcast_id} started to {recipients} users",
                admin_id,
            )
            await show_panel(
                update,
                context,
                t(lang, "admin_broadcast_started"),
                admin_menu(lang),
                answer_text=t(lang, "admin_broadcast_started"),
            )
            return

        if sub == "cancel":
            if context.user_data is not None:
                context.user_data.pop("awaiting_broadcast", None)
                context.user_data.pop("broadcast_text", None)
            await show_panel(
                update,
                context,
                t(lang, "admin_title"),
                admin_menu(lang),
                answer_text=t(lang, "admin_broadcast_aborted"),
            )
            return

        if not await features.is_enabled("broadcasts_enabled", True):
            await answer_callback(update, t(lang, "admin_broadcast_disabled"), show_alert=True)
            return
        recipients = await users.count_broadcast_recipients()
        if recipients == 0:
            await answer_callback(update, t(lang, "no_recipients"), show_alert=True)
            return
        if context.user_data is not None:
            context.user_data["awaiting_broadcast"] = True
            context.user_data.pop("broadcast_text", None)
        await show_panel(
            update,
            context,
            t(lang, "admin_broadcast_prompt"),
            broadcast_cancel_keyboard(lang),
        )
        return

    # Unknown admin callback: return to the panel root.
    await show_panel(update, context, t(lang, "admin_title"), admin_menu(lang))
