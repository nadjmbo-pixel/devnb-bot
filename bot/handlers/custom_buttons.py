"""Custom buttons builder — clean, single state machine.

Flow
----
Admin sends /buttons -> draft editor.
  "Add button"    -> label -> text -> file/skip -> back to editor
  "Add option"    -> choose button -> label -> text -> file/skip -> editor
  "Confirm"       -> publishes all draft buttons+options to SQLite
  "Published"     -> manage published buttons (edit text/file, add/delete options)

Users see published buttons in the main menu; pressing one shows its text,
file and sub-options.

State lives in ``context.user_data['cb_wizard']`` with a single ``step``.
Both text and media handlers call :func:`handle_button_input` FIRST, so a
photo sent during a "file" step is stored instead of being echoed back.
"""

from __future__ import annotations

import logging
from html import escape
from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from bot.database.custom_buttons import CustomButtonRepository
from bot.keyboards import back_to_main, developer_menu
from bot.keyboards import callbacks as cb
from bot.services.i18n import t
from bot.utils.decorators import admin_only
from bot.utils.formatting import truncate
from bot.utils.telegram_ui import answer_callback, get_lang, show_panel

logger = logging.getLogger(__name__)

# Wizard steps
STEP_LABEL = "label"
STEP_EDIT_LABEL = "edit_label"
STEP_TEXT = "text"
STEP_FILE = "file"
STEP_OPT_LABEL = "opt_label"
STEP_OPT_TEXT = "opt_text"
STEP_OPT_FILE = "opt_file"
STEP_LIVE_TEXT = "live_text"
STEP_LIVE_FILE = "live_file"
STEP_LIVE_OPT_LABEL = "live_opt_label"
STEP_LIVE_OPT_TEXT = "live_opt_text"
STEP_LIVE_OPT_CREATE_TEXT = "live_opt_create_text"
STEP_LIVE_OPT_CREATE_FILE = "live_opt_create_file"
STEP_LIVE_OPT_FILE = "live_opt_file"

FILE_STEPS = (STEP_FILE, STEP_OPT_FILE, STEP_LIVE_FILE, STEP_LIVE_OPT_FILE, STEP_LIVE_OPT_CREATE_FILE)


def _repo(context: ContextTypes.DEFAULT_TYPE) -> CustomButtonRepository:
    return context.bot_data["custom_buttons"]


# ------------------------------------------------------------------ state
def _state(user_data: dict[str, Any]) -> dict[str, Any]:
    if "cb_wizard" not in user_data:
        user_data["cb_wizard"] = {"step": None, "buttons": []}
    return user_data["cb_wizard"]


def _is_busy(context: ContextTypes.DEFAULT_TYPE) -> bool:
    data = context.user_data or {}
    return bool(data.get("cb_wizard", {}).get("step"))


def _new_button(label: str) -> dict[str, Any]:
    return {
        "label": label,
        "text": "",
        "file_id": None,
        "file_type": None,
        "options": [],
    }


def _new_option(label: str) -> dict[str, Any]:
    return {"label": label, "text": "", "file_id": None, "file_type": None}


# ------------------------------------------------------------------ panels
def _draft_text(lang: str, buttons: list[dict[str, Any]]) -> str:
    if not buttons:
        return t(lang, "draft_empty")
    lines = [t(lang, "draft_title", count=len(buttons)), ""]
    for index, button in enumerate(buttons):
        opts = button.get("options", [])
        opt_text = ""
        if opts:
            opt_text = "\n   " + "\n   ".join(
                f"• {escape(str(o.get('label', '')))}" for o in opts[:5]
            )
            if len(opts) > 5:
                opt_text += f"\n   … (+{len(opts) - 5})"
        lines.append(f"{index + 1}. <b>{escape(str(button.get('label', '')))}</b>{opt_text}")
    return "\n".join(lines)


def _draft_keyboard(lang: str, buttons: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for index, button in enumerate(buttons):
        rows.append(
            [
                InlineKeyboardButton(
                    truncate(f"✏️ {button['label']}", 40),
                    callback_data=f"btn:editlbl:{index}",
                ),
                InlineKeyboardButton("📝", callback_data=f"btn:edittext:{index}"),
                InlineKeyboardButton("📎", callback_data=f"btn:editfile:{index}"),
                InlineKeyboardButton("🗑", callback_data=f"btn:deldraft:{index}"),
            ]
        )
        for opt_index, opt in enumerate(button.get("options", [])):
            rows.append(
                [
                    InlineKeyboardButton(
                        truncate(f"  └ {opt['label']}", 44),
                        callback_data=f"btn:optedit:{index}:{opt_index}",
                    ),
                    InlineKeyboardButton(
                        "🗑", callback_data=f"btn:optdel:{index}:{opt_index}"
                    ),
                ]
            )
    rows.append(
        [
            InlineKeyboardButton(t(lang, "draft_add_button"), callback_data="btn:add"),
            InlineKeyboardButton(t(lang, "draft_add_option"), callback_data="btn:optpick"),
        ]
    )
    if buttons:
        rows.append(
            [
                InlineKeyboardButton(t(lang, "draft_confirm"), callback_data="btn:confirm"),
                InlineKeyboardButton(t(lang, "draft_cancel"), callback_data="btn:cancel"),
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(t(lang, "draft_published"), callback_data="btn:live"),
            InlineKeyboardButton(t(lang, "btn_back_dev"), callback_data="dash:home"),
        ]
    )
    return InlineKeyboardMarkup(rows)


async def _show_draft(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str, answer: str | None = None
) -> None:
    st = _state(context.user_data or {})
    await show_panel(
        update,
        context,
        _draft_text(lang, st["buttons"]),
        _draft_keyboard(lang, st["buttons"]),
        answer_text=answer,
    )


async def _show_live(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str, answer: str | None = None
) -> None:
    buttons = await _repo(context).all()
    rows: list[list[InlineKeyboardButton]] = []
    for button in buttons:
        opts = await _repo(context).options_for_button(int(button["id"]))
        rows.append(
            [
                InlineKeyboardButton(
                    truncate(f"📁 {button['label']}", 40),
                    callback_data=f"btn:liveview:{int(button['id'])}",
                ),
                InlineKeyboardButton(t(lang, "draft_add_option"), callback_data=f"btn:liveaddopt:{int(button['id'])}"),
                InlineKeyboardButton("🗑", callback_data=f"btn:livedel:{int(button['id'])}"),
            ]
        )
    rows.append([InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:menu")])
    text = t(lang, "live_buttons_title", count=len(buttons))
    await show_panel(update, context, text, InlineKeyboardMarkup(rows), answer_text=answer)


async def _show_live_detail(
    update: Update, context: ContextTypes.DEFAULT_TYPE, button_id: int, lang: str
) -> None:
    button = await _repo(context).get(button_id)
    if button is None:
        await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
        return
    opts = await _repo(context).options_for_button(button_id)
    text = f"<b>{escape(str(button['label']))}</b>\n\n{escape(str(button['text'] or ''))}"
    if button.get("file_id"):
        text += f"\n\n{t(lang, 'draft_file_attached')}"
    if opts:
        text += "\n\n" + t(lang, "draft_options_list")
        text += "\n" + "\n".join(
            f"• <b>{escape(str(o['label']))}</b>: {escape(str(o['text'] or ''))}" for o in opts
        )
    rows = [
        [
            InlineKeyboardButton(t(lang, "draft_edit_text"), callback_data=f"btn:liveedittext:{button_id}"),
            InlineKeyboardButton(t(lang, "draft_edit_file"), callback_data=f"btn:liveeditfile:{button_id}"),
        ],
        [InlineKeyboardButton(t(lang, "draft_add_option"), callback_data=f"btn:liveaddopt:{button_id}")],
    ]
    for opt in opts:
        rows.append(
            [
                InlineKeyboardButton(
                    truncate(str(opt["label"]), 40),
                    callback_data=f"btn:liveoptview:{int(opt['id'])}",
                ),
                InlineKeyboardButton("🗑", callback_data=f"btn:liveoptdel:{int(opt['id'])}"),
            ]
        )
    rows.append([InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")])
    await show_panel(update, context, text, InlineKeyboardMarkup(rows))


# ------------------------------------------------------------------ entry
@admin_only
async def custom_button_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user is None:
        return
    lang = get_lang(context, update)
    args = list(context.args or [])
    if args and args[0].lower() == "live":
        await _show_live(update, context, lang)
        return
    await _show_draft(update, context, lang)


# ------------------------------------------------------------------ input (text + media)
async def handle_button_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Consume button-wizard input. Returns True if the message was handled.

    MUST be called at the very start of text/media handlers so that a photo
    sent during a FILE step is stored, not echoed back.
    """
    user = update.effective_user
    message = update.effective_message
    if user is None or message is None:
        return False
    config = context.bot_data.get("config")
    if config is None or not config.is_admin(user.id):
        return False
    st = _state(context.user_data or {})
    step = st.get("step")
    if not step:
        return False

    lang = get_lang(context, update)
    photo = message.photo[-1] if message.photo else None
    document = message.document
    text = (message.text or "").strip()
    file_id: str | None = None
    file_type: str | None = None
    if document:
        file_id, file_type = document.file_id, "document"
    elif photo:
        file_id, file_type = photo.file_id, "photo"

    # ---------------- FILE steps: attach photo/doc, or skip with any text
    if step in FILE_STEPS:
        st["step"] = None
        target = st.pop("target", None)
        if step == STEP_FILE and isinstance(target, int):
            st["buttons"][target]["file_id"] = file_id
            st["buttons"][target]["file_type"] = file_type
        elif step == STEP_OPT_FILE and isinstance(target, (tuple, list)) and len(target) == 2:
            bi, oi = target
            if 0 <= bi < len(st["buttons"]):
                opts = st["buttons"][bi].setdefault("options", [])
                if 0 <= oi < len(opts):
                    opts[oi]["file_id"] = file_id
                    opts[oi]["file_type"] = file_type
        elif step == STEP_LIVE_FILE and isinstance(target, int):
            if file_id:
                await _repo(context).update(target, file_id=file_id, file_type=file_type)
            await _show_live_detail(update, context, target, lang)
            await answer_callback(update, t(lang, "draft_file_saved"))
            return True
        elif step == STEP_LIVE_OPT_FILE and isinstance(target, int):
            if file_id:
                await _repo(context).update_option(target, file_id=file_id, file_type=file_type)
            opt = await _repo(context).get_option(target)
            if opt:
                await show_panel(
                    update, context,
                    f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}",
                    InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")]]),
                )
            await answer_callback(update, t(lang, "draft_file_saved"))
            return True
        elif step == STEP_LIVE_OPT_CREATE_FILE and isinstance(target, int):
            if file_id:
                await _repo(context).update_option(target, file_id=file_id, file_type=file_type)
            opt = await _repo(context).get_option(target)
            if opt:
                await show_panel(
                    update, context,
                    f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}",
                    InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")]]),
                )
            await answer_callback(update, t(lang, "draft_file_saved") if file_id else t(lang, "draft_file_skipped"))
            return True
        await _show_draft(update, context, lang, t(lang, "draft_file_saved") if file_id else t(lang, "draft_file_skipped"))
        return True

    # ---------------- TEXT steps
    if not text:
        await message.reply_text(t(lang, "draft_need_text"))
        return True

    if step == STEP_LABEL:
        st["buttons"].append(_new_button(text))
        st["step"] = STEP_TEXT
        st["target"] = len(st["buttons"]) - 1
        await message.reply_text(t(lang, "draft_add_text_prompt"))
        return True

    if step == STEP_EDIT_LABEL:
        target = st.pop("target", None)
        if isinstance(target, int) and 0 <= target < len(st["buttons"]):
            st["buttons"][target]["label"] = text
        await _show_draft(update, context, lang, t(lang, "draft_label_updated"))
        return True

    if step == STEP_TEXT:
        target = st.get("target")
        if isinstance(target, int) and 0 <= target < len(st["buttons"]):
            st["buttons"][target]["text"] = text
        st["step"] = STEP_FILE
        await message.reply_text(t(lang, "draft_send_file_prompt"))
        return True

    if step == STEP_OPT_LABEL:
        bi = st.get("target")
        if isinstance(bi, int) and 0 <= bi < len(st["buttons"]):
            st["buttons"][bi].setdefault("options", []).append(_new_option(text))
            st["step"] = STEP_OPT_TEXT
            st["target"] = (bi, len(st["buttons"][bi]["options"]) - 1)
        await message.reply_text(t(lang, "draft_add_option_text_prompt"))
        return True

    if step == STEP_OPT_TEXT:
        target = st.get("target")
        if isinstance(target, tuple) and len(target) == 2:
            bi, oi = target
            if 0 <= bi < len(st["buttons"]):
                opts = st["buttons"][bi].setdefault("options", [])
                if 0 <= oi < len(opts):
                    opts[oi]["text"] = text
        st["step"] = STEP_OPT_FILE
        await message.reply_text(t(lang, "draft_send_file_prompt"))
        return True

    if step == STEP_LIVE_TEXT:
        button_id = st.pop("target", None)
        if isinstance(button_id, int):
            await _repo(context).update(button_id, text=text)
            await _show_live_detail(update, context, button_id, lang)
            await answer_callback(update, t(lang, "draft_button_updated"))
        return True

    if step == STEP_LIVE_OPT_TEXT:
        option_id = st.pop("target", None)
        if isinstance(option_id, int):
            await _repo(context).update_option(option_id, text=text)
            opt = await _repo(context).get_option(option_id)
            if opt:
                await show_panel(
                    update, context,
                    f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}",
                    InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")]]),
                )
            await answer_callback(update, t(lang, "draft_option_updated"))
        return True

    if step == STEP_LIVE_OPT_LABEL:
        bid = st.get("target")
        label = text
        st["step"] = STEP_LIVE_OPT_CREATE_TEXT
        st["pending_option"] = {"button_id": bid, "label": label}
        await message.reply_text(t(lang, "draft_add_option_text_prompt"))
        return True

    if step == STEP_LIVE_OPT_CREATE_TEXT:
        pending = st.get("pending_option", {})
        bid = pending.get("button_id")
        label = pending.get("label", "")
        if isinstance(bid, int):
            option = await _repo(context).create_option(
                button_id=bid, label=label, text=text
            )
            st.pop("pending_option", None)
            st["step"] = STEP_LIVE_OPT_CREATE_FILE
            st["target"] = int(option["id"])
        await message.reply_text(t(lang, "draft_send_file_prompt"))
        return True

    if step == STEP_LIVE_OPT_CREATE_FILE:
        option_id = st.pop("target", None)
        if isinstance(option_id, int):
            if file_id:
                await _repo(context).update_option(option_id, file_id=file_id, file_type=file_type)
            opt = await _repo(context).get_option(option_id)
            if opt:
                await show_panel(
                    update, context,
                    f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}",
                    InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")]]),
                )
        await answer_callback(update, t(lang, "draft_file_saved") if file_id else t(lang, "draft_file_skipped"))
        return True

    return False


# ------------------------------------------------------------------ callbacks
async def custom_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user = update.effective_user
    if query is None or user is None:
        return
    data = query.data or ""
    lang = get_lang(context, update)
    config = context.bot_data["config"]
    is_admin = config.is_admin(user.id)

    # ---------------- PUBLIC: view a published button / option
    if data.startswith("btn:view:"):
        try:
            button_id = int(data.rsplit(":", 1)[1])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
            return
        button = await _repo(context).get(button_id)
        if button is None:
            await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
            return
        opts = await _repo(context).options_for_button(button_id)
        text = f"<b>{escape(str(button['label']))}</b>\n\n{escape(str(button['text'] or ''))}"
        if button.get("file_id"):
            if button["file_type"] == "photo":
                try:
                    await context.bot.send_photo(chat_id=query.message.chat_id, photo=button["file_id"], caption=escape(str(button["text"] or ""))[:1000])
                except Exception:
                    pass
            else:
                try:
                    await context.bot.send_document(chat_id=query.message.chat_id, document=button["file_id"], caption=escape(str(button["text"] or ""))[:1000])
                except Exception:
                    pass
        rows = [
            [InlineKeyboardButton(truncate(str(o["label"]), 40), callback_data=cb.btn_view_option(int(o["id"])))]
            for o in opts
        ]
        rows.append([InlineKeyboardButton(t(lang, "btn_back"), callback_data=cb.MENU_MAIN)])
        await show_panel(update, context, text, InlineKeyboardMarkup(rows))
        return

    if data.startswith("btn:view_opt:"):
        try:
            option_id = int(data.rsplit(":", 1)[1])
        except (IndexError, ValueError):
            await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
            return
        opt = await _repo(context).get_option(option_id)
        if opt is None:
            await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
            return
        text = f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}"
        if opt.get("file_id"):
            if opt["file_type"] == "photo":
                try:
                    await context.bot.send_photo(chat_id=query.message.chat_id, photo=opt["file_id"], caption=escape(str(opt["text"] or ""))[:1000])
                except Exception:
                    pass
            else:
                try:
                    await context.bot.send_document(chat_id=query.message.chat_id, document=opt["file_id"], caption=escape(str(opt["text"] or ""))[:1000])
                except Exception:
                    pass
        await show_panel(
            update, context, text,
            InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "btn_back"), callback_data=cb.MENU_MAIN)]]),
        )
        return

    if not is_admin:
        await answer_callback(update, t(lang, "admin_denied"), show_alert=True)
        return

    st = _state(context.user_data or {})
    st["step"] = None  # clear any stale step when navigating

    # ---------------- ADMIN: draft editor
    if data == "btn:menu":
        await _show_draft(update, context, lang)
        return

    if data == "btn:add":
        st["step"] = STEP_LABEL
        await show_panel(update, context, t(lang, "draft_add_label_prompt"), back_to_main(lang))
        return

    if data == "btn:optpick":
        buttons = st["buttons"]
        if not buttons:
            await answer_callback(update, t(lang, "draft_no_buttons"), show_alert=True)
            return
        rows = [
            [InlineKeyboardButton(truncate(str(b["label"]), 45), callback_data=f"btn:optadd:{i}")]
            for i, b in enumerate(buttons)
        ]
        rows.append([InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:menu")])
        await show_panel(update, context, t(lang, "draft_choose_button"), InlineKeyboardMarkup(rows))
        return

    if data.startswith("btn:optadd:"):
        bi = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_OPT_LABEL
        st["target"] = bi
        await show_panel(update, context, t(lang, "draft_add_option_label_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:editlbl:"):
        bi = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_EDIT_LABEL
        st["target"] = bi
        await show_panel(update, context, t(lang, "draft_edit_label_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:edittext:"):
        bi = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_TEXT
        st["target"] = bi
        await show_panel(update, context, t(lang, "draft_edit_text_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:editfile:"):
        bi = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_FILE
        st["target"] = bi
        await show_panel(update, context, t(lang, "draft_send_file_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:optedit:"):
        _, bi, oi = data.split(":")
        st["step"] = STEP_OPT_TEXT
        st["target"] = (int(bi), int(oi))
        await show_panel(update, context, t(lang, "draft_edit_option_text_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:optdel:"):
        _, bi, oi = data.split(":")
        bi, oi = int(bi), int(oi)
        if 0 <= bi < len(st["buttons"]):
            opts = st["buttons"][bi].get("options", [])
            if 0 <= oi < len(opts):
                del opts[oi]
        await _show_draft(update, context, lang, t(lang, "draft_option_removed"))
        return

    if data.startswith("btn:deldraft:"):
        bi = int(data.rsplit(":", 1)[1])
        if 0 <= bi < len(st["buttons"]):
            del st["buttons"][bi]
        await _show_draft(update, context, lang, t(lang, "draft_button_removed"))
        return

    if data == "btn:confirm":
        buttons = st["buttons"]
        if not buttons:
            await answer_callback(update, t(lang, "draft_empty"), show_alert=True)
            return
        for button in buttons:
            new_button = await _repo(context).create(
                label=str(button["label"]),
                text=str(button.get("text", "")),
                file_id=button.get("file_id"),
                file_type=button.get("file_type"),
                created_by=user.id,
            )
            for opt in button.get("options", []):
                await _repo(context).create_option(
                    button_id=int(new_button["id"]),
                    label=str(opt["label"]),
                    text=str(opt.get("text", "")),
                    file_id=opt.get("file_id"),
                    file_type=opt.get("file_type"),
                )
        st["buttons"] = []
        await _show_live(update, context, lang, t(lang, "draft_confirmed"))
        return

    if data == "btn:cancel":
        st["buttons"] = []
        await _show_draft(update, context, lang, t(lang, "draft_cancelled"))
        return

    # ---------------- ADMIN: published buttons
    if data == "btn:live":
        await _show_live(update, context, lang)
        return

    if data.startswith("btn:liveview:"):
        await _show_live_detail(update, context, int(data.rsplit(":", 1)[1]), lang)
        return

    if data.startswith("btn:liveaddopt:"):
        bid = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_LIVE_OPT_LABEL
        st["target"] = bid
        await show_panel(update, context, t(lang, "draft_add_option_label_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:liveedittext:"):
        bid = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_LIVE_TEXT
        st["target"] = bid
        await show_panel(update, context, t(lang, "draft_edit_text_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:liveeditfile:"):
        bid = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_LIVE_FILE
        st["target"] = bid
        await show_panel(update, context, t(lang, "draft_send_file_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:livedel:"):
        bid = int(data.rsplit(":", 1)[1])
        await _repo(context).remove(bid)
        await _show_live(update, context, lang, t(lang, "draft_button_removed"))
        return

    if data.startswith("btn:liveoptview:"):
        oid = int(data.rsplit(":", 1)[1])
        opt = await _repo(context).get_option(oid)
        if opt is None:
            await answer_callback(update, t(lang, "draft_not_found"), show_alert=True)
            return
        text = f"<b>{escape(str(opt['label']))}</b>\n\n{escape(str(opt['text'] or ''))}"
        rows = [
            [
                InlineKeyboardButton(t(lang, "draft_edit_text"), callback_data=f"btn:liveoptedittext:{oid}"),
                InlineKeyboardButton(t(lang, "draft_edit_file"), callback_data=f"btn:liveopteditfile:{oid}"),
                InlineKeyboardButton("🗑", callback_data=f"btn:liveoptdel:{oid}"),
            ],
            [InlineKeyboardButton(t(lang, "btn_back"), callback_data="btn:live")],
        ]
        await show_panel(update, context, text, InlineKeyboardMarkup(rows))
        return

    if data.startswith("btn:liveoptedittext:"):
        oid = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_LIVE_OPT_TEXT
        st["target"] = oid
        await show_panel(update, context, t(lang, "draft_edit_option_text_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:liveopteditfile:"):
        oid = int(data.rsplit(":", 1)[1])
        st["step"] = STEP_LIVE_OPT_FILE
        st["target"] = oid
        await show_panel(update, context, t(lang, "draft_send_file_prompt"), back_to_main(lang))
        return

    if data.startswith("btn:liveoptdel:"):
        oid = int(data.rsplit(":", 1)[1])
        opt = await _repo(context).get_option(oid)
        bid = int(opt["button_id"]) if opt else 0
        await _repo(context).remove_option(oid)
        if bid:
            await _show_live_detail(update, context, bid, lang)
        return

    await answer_callback(update)
