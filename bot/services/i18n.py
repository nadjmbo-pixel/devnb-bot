"""Tiny dictionary based internationalisation (Arabic + English).

Add a new key to *both* language dictionaries. ``tests/test_i18n.py`` verifies
that both languages always contain the same keys.
"""

from __future__ import annotations

LANGUAGE_NAMES = {"ar": "العربية", "en": "English"}

TRANSLATIONS: dict[str, dict[str, str]] = {
    "ar": {
        # ---------------------------------------------------------- general
        "welcome": (
            "👋 أهلاً {name}!\n\n"
            "هذا بوت <b>AI Developer Platform</b> — قاعدة احترافية قابلة للتطوير.\n\n"
            "اختر أحد الخيارات من القائمة:"
        ),
        "main_menu": "🏠 <b>القائمة الرئيسية</b>\n\nاختر أحد الخيارات:",
        "help_text": (
            "📚 <b>المساعدة</b>\n\n"
            "<b>الأوامر:</b>\n"
            "/start — القائمة الرئيسية\n"
            "/help — هذه المساعدة\n"
            "/settings — الإعدادات\n"
            "/myid — عرض معرّفك في تيليغرام\n"
            "/admin — لوحة الإدارة (للمالك فقط)\n\n"
            "<b>الوسائط:</b>\n"
            "أرسل نصًا أو صورة أو ملفًا وسيتعامل معها البوت.\n\n"
            "<b>الإدارة:</b>\n"
            "لوحة الإدارة متاحة لمالك البوت فقط، والمحدد في ADMIN_IDS داخل .env."
        ),
        "about_text": (
            "🤖 <b>AI Developer Platform</b>\n"
            "الإصدار: 1.0.0\n"
            "Python + python-telegram-bot + SQLite\n\n"
            "بوت قاعدة احترافي قابل للتطوير عبر OpenCode.\n"
            "راجع README.md لإضافة ميزات جديدة بأمان."
        ),
        "chat_info": (
            "💬 أرسل لي أي رسالة نصية، أو صورة، أو ملفًا وسأرد عليك.\n\n"
            "جرّب إرسال نص الآن."
        ),
        "myid_text": "🆔 معرّفك في تيليغرام: <code>{id}</code>",
        "myid_admin_hint": "👑 هذا المعرّف مسجّل كمدير للبوت.",
        "myid_owner_hint": (
            "ℹ️ إن كنت مالك البوت، ضع هذا المعرّف في ADMIN_IDS داخل ملف .env "
            "ثم أعد التشغيل لتفعيل لوحة الإدارة."
        ),
        "file_demo_caption": "📄 ملف تجريبي من بوت AI Developer Platform.",
        "echo_received": (
            "✅ وصلتني رسالتك ({chars} حرفًا):\n\n"
            "<i>{text}</i>\n\n"
            "أرسل /start للقائمة الرئيسية."
        ),
        "unknown_command": "❓ أمر غير معروف. أرسل /start للقائمة الرئيسية.",
        "no_file": "لا يوجد ملف محفوظ. أرسل صورة أو ملفًا أولًا.",
        "broadcast_text_only": "📝 أرسل الإشعار كنص فقط، أو اضغط إلغاء.",
        "no_recipients": "لا يوجد مستخدمون مؤهلون للإرسال حاليًا.",
        # ---------------------------------------------------------- settings
        "settings_title": (
            "⚙️ <b>الإعدادات</b>\n\n"
            "🌐 اللغة: {lang}\n"
            "🔔 الإشعارات: {notif}"
        ),
        "choose_language": "🌐 اختر اللغة:",
        "language_set": "✅ تم تغيير اللغة إلى العربية.",
        "notifications_enabled_msg": "🔔 تم تفعيل إشعارات البوت.",
        "notifications_disabled_msg": "🔕 تم تعطيل إشعارات البوت.",
        # ------------------------------------------------------------ media
        "photo_received": (
            "🖼 <b>تم استلام الصورة</b>\n"
            "الحجم: {size}\n\n"
            "يمكنك إعادة إرسالها إليك أو العودة للقائمة."
        ),
        "document_received": (
            "📎 <b>تم استلام الملف</b>\n"
            "الاسم: <code>{name}</code>\n"
            "الحجم: {size}\n\n"
            "يمكنك إعادة إرساله إليك أو العودة للقائمة."
        ),
        "file_sent": "✅ تم إرسال الملف.",
        "media_disabled": "📵 استقبال الوسائط معطّل حاليًا. جرّب لاحقًا.",
        # ----------------------------------------------------------- status
        "banned": "⛔ تم حظرك من استخدام هذا البوت.",
        "maintenance": "🛠 البوت في وضع الصيانة حاليًا. يرجى المحاولة لاحقًا.",
        "chat_disabled": "💤 الدردشة النصية معطّلة حاليًا.",
        "error_generic": "⚠️ حدث خطأ غير متوقع. تم تسجيله وسيتم مراجعته.",
        "admin_denied": "⛔ هذا الأمر متاح لمدير البوت فقط.",
        "admin_denied_short": "غير مصرّح.",
        # ------------------------------------------------------------ admin
        "admin_title": "🛠 <b>لوحة الإدارة</b>\n\nاختر قسمًا:",
        "admin_stats_title": (
            "📊 <b>إحصائيات البوت</b>\n\n"
            "👥 إجمالي المستخدمين: <b>{users}</b>\n"
            "🆕 اليوم: <b>{new_today}</b>\n"
            "🟢 نشط اليوم: <b>{active_today}</b>\n"
            "🚫 المحظورون: <b>{banned}</b>\n"
            "💬 إجمالي الرسائل: <b>{messages}</b>\n"
            "❌ الأخطاء: <b>{errors}</b>\n"
            "⚠️ التحذيرات: <b>{warnings}</b>\n"
            "💾 حجم القاعدة: <b>{db_size}</b>\n"
            "⏱ مدة التشغيل: <b>{uptime}</b>\n\n"
            "⚙️ <b>الخصائص:</b>\n{features}"
        ),
        "admin_users_title": (
            "👥 <b>المستخدمون</b> ({total})\n"
            "الصفحة {page}/{pages}\n\n"
            "اختر مستخدمًا لإدارته:"
        ),
        "admin_user_details": (
            "👤 <b>بيانات المستخدم</b>\n\n"
            "🆔 <code>{tg_id}</code>\n"
            "👤 الاسم: {name}\n"
            "🔗 المعرف: {username}\n"
            "🌐 اللغة: {language}\n"
            "🚫 محظور: {banned}\n"
            "🔔 الإشعارات: {notifications}\n"
            "💬 الرسائل: {messages}\n"
            "📅 الانضمام: {created}\n"
            "🕒 آخر نشاط: {last_seen}"
        ),
        "admin_features_title": (
            "⚙️ <b>خصائص البوت</b>\n\n"
            "اضغط على أي خصيصة لتشغيلها أو إيقافها:"
        ),
        "admin_errors_title": "❌ <b>آخر الأخطاء والأحداث</b>\n\n{items}",
        "admin_logs_title": "📜 <b>آخر سطور السجل</b>\n\n<pre>{logs}</pre>",
        "admin_broadcasts_title": "📢 <b>سجل الإشعارات</b>\n\n{items}",
        "admin_broadcast_prompt": (
            "📢 <b>إشعار جماعي</b>\n\n"
            "أرسل نص الإشعار الآن (رسالة واحدة).\n"
            "سيُرسل إلى المستخدمين الذين فعّلوا الإشعارات فقط."
        ),
        "admin_broadcast_preview": (
            "📢 <b>معاينة الإشعار</b>\n\n{text}\n\n"
            "👥 سيُرسل إلى <b>{count}</b> مستخدمًا. تأكيد الإرسال؟"
        ),
        "admin_broadcast_too_long": "⚠️ النص طويل جدًا (الحد 3500 حرف).",
        "admin_broadcast_started": "🚀 بدأ الإرسال في الخلفية. ستصل النتيجة هنا.",
        "admin_broadcast_report": "✅ <b>اكتمل الإرسال</b>\n\nنجح: <b>{sent}</b>\nفشل: <b>{failed}</b>",
        "admin_broadcast_aborted": "✖️ تم إلغاء الإشعار.",
        "admin_broadcast_disabled": "⚙️ خاصية الإشعارات معطّلة. فعّلها أولًا.",
        "admin_broadcast_empty": "لا يوجد نص للإرسال. ابدأ من جديد.",
        "admin_broadcast_failed": "❌ فشل الإرسال: {error}",
        "admin_backup_done": (
            "💾 <b>نسخة احتياطية</b>\n\n"
            "الملف: <code>{name}</code>\n"
            "الحجم: {size}\n"
            "المسار: <code>{path}</code>"
        ),
        "admin_backup_failed": "❌ فشل إنشاء النسخة الاحتياطية: {error}",
        "admin_feature_toggled": "✅ تم تحديث «{feature}» إلى: {state}",
        "admin_user_not_found": "❌ المستخدم غير موجود.",
        "admin_protected_user": "🛡 لا يمكن تعديل حساب مدير البوت.",
        "admin_user_banned_msg": "🚫 تم حظر المستخدم {name}.",
        "admin_user_unbanned_msg": "✅ تم إلغاء حظر المستخدم {name}.",
        "admin_delete_confirm": (
            "🗑 <b>تأكيد الحذف</b>\n\n"
            "سيتم حذف المستخدم {name} (<code>{tg_id}</code>) نهائيًا.\n"
            "سيتم إنشاء نسخة احتياطية قبل الحذف.\n\n"
            "هل أنت متأكد؟"
        ),
        "admin_user_deleted": "✅ تم حذف المستخدم <code>{tg_id}</code> (مع نسخة احتياطية).",
        "admin_delete_failed": "❌ فشل الحذف: {error}",
        "admin_empty_errors": "لا توجد أخطاء مسجلة. 🎉",
        "admin_empty_logs": "لا توجد سطور سجل بعد.",
        "admin_empty_broadcasts": "لا توجد إشعارات سابقة.",
        "admin_no_users": "لا يوجد مستخدمون بعد.",
        "broadcast_history_line": "#{id} • {status} • ✅ {sent} / ❌ {failed} • {date}",
        # --------------------------------------------------------- features
        "feature_chat_enabled": "الدردشة النصية",
        "feature_media_enabled": "الصور والملفات",
        "feature_broadcasts_enabled": "الإشعارات الجماعية",
        "feature_maintenance_mode": "وضع الصيانة",
        "feature_state_on": "مفعّلة",
        "feature_state_off": "معطّلة",
        "yes": "نعم",
        "no": "لا",
        # ---------------------------------------------------------- buttons
        "btn_chat": "💬 الدردشة",
        "btn_help": "📚 المساعدة",
        "btn_settings": "⚙️ الإعدادات",
        "btn_about": "ℹ️ حول البوت",
        "btn_file": "📄 ملف تجريبي",
        "btn_myid": "🆔 معرّفي",
        "btn_admin": "🛠 الإدارة",
        "btn_menu": "🏠 القائمة",
        "btn_back": "🔙 رجوع",
        "btn_close": "✖️ إغلاق",
        "btn_language": "🌐 اللغة",
        "btn_notifications_on": "🔔 الإشعارات: مفعّلة",
        "btn_notifications_off": "🔕 الإشعارات: معطّلة",
        "btn_stats": "📊 الإحصائيات",
        "btn_users": "👥 المستخدمون",
        "btn_broadcast": "📢 إشعار جماعي",
        "btn_features": "⚙️ الخصائص",
        "btn_errors": "❌ الأخطاء",
        "btn_logs": "📜 السجل",
        "btn_backup": "💾 نسخة احتياطية",
        "btn_broadcasts": "📢 سجل الإشعارات",
        "btn_ban": "🚫 حظر",
        "btn_unban": "✅ إلغاء الحظر",
        "btn_delete": "🗑 حذف",
        "btn_send": "🚀 إرسال",
        "btn_cancel": "✖️ إلغاء",
        "btn_send_back": "📤 أعد إرساله إليّ",
        "btn_next": "التالي ▶️",
        "btn_prev": "◀️ السابق",
    },
    "en": {
        # ---------------------------------------------------------- general
        "welcome": (
            "👋 Welcome, {name}!\n\n"
            "This is <b>AI Developer Platform</b> — a professional, extensible "
            "Telegram bot base.\n\n"
            "Pick an option from the menu:"
        ),
        "main_menu": "🏠 <b>Main menu</b>\n\nPick an option:",
        "help_text": (
            "📚 <b>Help</b>\n\n"
            "<b>Commands:</b>\n"
            "/start — main menu\n"
            "/help — this help\n"
            "/settings — settings\n"
            "/myid — show your Telegram ID\n"
            "/admin — admin panel (owner only)\n\n"
            "<b>Media:</b>\n"
            "Send text, a photo or a document and the bot will handle it.\n\n"
            "<b>Administration:</b>\n"
            "The admin panel is restricted to the owner configured in ADMIN_IDS (.env)."
        ),
        "about_text": (
            "🤖 <b>AI Developer Platform</b>\n"
            "Version: 1.0.0\n"
            "Python + python-telegram-bot + SQLite\n\n"
            "A professional bot base built to grow with OpenCode.\n"
            "See README.md to add new features safely."
        ),
        "chat_info": (
            "💬 Send me any text message, photo or document and I will reply.\n\n"
            "Try sending some text now."
        ),
        "myid_text": "🆔 Your Telegram ID: <code>{id}</code>",
        "myid_admin_hint": "👑 This ID is registered as a bot administrator.",
        "myid_owner_hint": (
            "ℹ️ If you are the bot owner, put this ID in ADMIN_IDS in your .env "
            "file and restart to enable the admin panel."
        ),
        "file_demo_caption": "📄 Demo file from the AI Developer Platform bot.",
        "echo_received": (
            "✅ I received your message ({chars} characters):\n\n"
            "<i>{text}</i>\n\n"
            "Send /start to open the main menu."
        ),
        "unknown_command": "❓ Unknown command. Send /start to open the main menu.",
        "no_file": "No saved file. Send a photo or a document first.",
        "broadcast_text_only": "📝 Send the broadcast as text only, or press cancel.",
        "no_recipients": "There are no eligible recipients right now.",
        # ---------------------------------------------------------- settings
        "settings_title": (
            "⚙️ <b>Settings</b>\n\n"
            "🌐 Language: {lang}\n"
            "🔔 Notifications: {notif}"
        ),
        "choose_language": "🌐 Choose a language:",
        "language_set": "✅ Language changed to English.",
        "notifications_enabled_msg": "🔔 Bot notifications enabled.",
        "notifications_disabled_msg": "🔕 Bot notifications disabled.",
        # ------------------------------------------------------------ media
        "photo_received": (
            "🖼 <b>Photo received</b>\n"
            "Size: {size}\n\n"
            "You can send it back to yourself or return to the menu."
        ),
        "document_received": (
            "📎 <b>Document received</b>\n"
            "Name: <code>{name}</code>\n"
            "Size: {size}\n\n"
            "You can send it back to yourself or return to the menu."
        ),
        "file_sent": "✅ File sent.",
        "media_disabled": "📵 Media handling is disabled right now. Try again later.",
        # ----------------------------------------------------------- status
        "banned": "⛔ You have been banned from using this bot.",
        "maintenance": "🛠 The bot is in maintenance mode. Please try again later.",
        "chat_disabled": "💤 Text chat is disabled right now.",
        "error_generic": "⚠️ An unexpected error occurred. It was logged for review.",
        "admin_denied": "⛔ This command is available to the bot administrator only.",
        "admin_denied_short": "Not authorised.",
        # ------------------------------------------------------------ admin
        "admin_title": "🛠 <b>Admin panel</b>\n\nChoose a section:",
        "admin_stats_title": (
            "📊 <b>Bot statistics</b>\n\n"
            "👥 Total users: <b>{users}</b>\n"
            "🆕 Today: <b>{new_today}</b>\n"
            "🟢 Active today: <b>{active_today}</b>\n"
            "🚫 Banned: <b>{banned}</b>\n"
            "💬 Total messages: <b>{messages}</b>\n"
            "❌ Errors: <b>{errors}</b>\n"
            "⚠️ Warnings: <b>{warnings}</b>\n"
            "💾 Database size: <b>{db_size}</b>\n"
            "⏱ Uptime: <b>{uptime}</b>\n\n"
            "⚙️ <b>Features:</b>\n{features}"
        ),
        "admin_users_title": (
            "👥 <b>Users</b> ({total})\n"
            "Page {page}/{pages}\n\n"
            "Pick a user to manage:"
        ),
        "admin_user_details": (
            "👤 <b>User details</b>\n\n"
            "🆔 <code>{tg_id}</code>\n"
            "👤 Name: {name}\n"
            "🔗 Username: {username}\n"
            "🌐 Language: {language}\n"
            "🚫 Banned: {banned}\n"
            "🔔 Notifications: {notifications}\n"
            "💬 Messages: {messages}\n"
            "📅 Joined: {created}\n"
            "🕒 Last seen: {last_seen}"
        ),
        "admin_features_title": (
            "⚙️ <b>Bot features</b>\n\n"
            "Tap a feature to turn it on or off:"
        ),
        "admin_errors_title": "❌ <b>Recent errors and events</b>\n\n{items}",
        "admin_logs_title": "📜 <b>Last log lines</b>\n\n<pre>{logs}</pre>",
        "admin_broadcasts_title": "📢 <b>Broadcast history</b>\n\n{items}",
        "admin_broadcast_prompt": (
            "📢 <b>Broadcast</b>\n\n"
            "Send the notification text now (one message).\n"
            "It will only be delivered to users who enabled notifications."
        ),
        "admin_broadcast_preview": (
            "📢 <b>Broadcast preview</b>\n\n{text}\n\n"
            "👥 It will be sent to <b>{count}</b> users. Confirm sending?"
        ),
        "admin_broadcast_too_long": "⚠️ The text is too long (limit: 3500 characters).",
        "admin_broadcast_started": "🚀 Sending started in the background. The result will arrive here.",
        "admin_broadcast_report": "✅ <b>Broadcast finished</b>\n\nSent: <b>{sent}</b>\nFailed: <b>{failed}</b>",
        "admin_broadcast_aborted": "✖️ Broadcast cancelled.",
        "admin_broadcast_disabled": "⚙️ Broadcasts are disabled. Enable the feature first.",
        "admin_broadcast_empty": "No broadcast text to send. Start again.",
        "admin_broadcast_failed": "❌ Broadcast failed: {error}",
        "admin_backup_done": (
            "💾 <b>Backup created</b>\n\n"
            "File: <code>{name}</code>\n"
            "Size: {size}\n"
            "Path: <code>{path}</code>"
        ),
        "admin_backup_failed": "❌ Backup failed: {error}",
        "admin_feature_toggled": "✅ «{feature}» is now {state}.",
        "admin_user_not_found": "❌ User not found.",
        "admin_protected_user": "🛡 Bot administrator accounts cannot be modified.",
        "admin_user_banned_msg": "🚫 User {name} has been banned.",
        "admin_user_unbanned_msg": "✅ User {name} has been unbanned.",
        "admin_delete_confirm": (
            "🗑 <b>Confirm deletion</b>\n\n"
            "User {name} (<code>{tg_id}</code>) will be permanently deleted.\n"
            "A backup will be created before deleting.\n\n"
            "Are you sure?"
        ),
        "admin_user_deleted": "✅ User <code>{tg_id}</code> deleted (backup created).",
        "admin_delete_failed": "❌ Deletion failed: {error}",
        "admin_empty_errors": "No errors logged. 🎉",
        "admin_empty_logs": "No log lines yet.",
        "admin_empty_broadcasts": "No broadcasts yet.",
        "admin_no_users": "No users yet.",
        "broadcast_history_line": "#{id} • {status} • ✅ {sent} / ❌ {failed} • {date}",
        # --------------------------------------------------------- features
        "feature_chat_enabled": "Text chat replies",
        "feature_media_enabled": "Photos and documents",
        "feature_broadcasts_enabled": "Admin broadcasts",
        "feature_maintenance_mode": "Maintenance mode",
        "feature_state_on": "enabled",
        "feature_state_off": "disabled",
        "yes": "yes",
        "no": "no",
        # ---------------------------------------------------------- buttons
        "btn_chat": "💬 Chat",
        "btn_help": "📚 Help",
        "btn_settings": "⚙️ Settings",
        "btn_about": "ℹ️ About",
        "btn_file": "📄 Demo file",
        "btn_myid": "🆔 My ID",
        "btn_admin": "🛠 Admin",
        "btn_menu": "🏠 Menu",
        "btn_back": "🔙 Back",
        "btn_close": "✖️ Close",
        "btn_language": "🌐 Language",
        "btn_notifications_on": "🔔 Notifications: on",
        "btn_notifications_off": "🔕 Notifications: off",
        "btn_stats": "📊 Statistics",
        "btn_users": "👥 Users",
        "btn_broadcast": "📢 Broadcast",
        "btn_features": "⚙️ Features",
        "btn_errors": "❌ Errors",
        "btn_logs": "📜 Logs",
        "btn_backup": "💾 Backup",
        "btn_broadcasts": "📢 Broadcast history",
        "btn_ban": "🚫 Ban",
        "btn_unban": "✅ Unban",
        "btn_delete": "🗑 Delete",
        "btn_send": "🚀 Send",
        "btn_cancel": "✖️ Cancel",
        "btn_send_back": "📤 Send it back to me",
        "btn_next": "Next ▶️",
        "btn_prev": "◀️ Previous",
    },
}


def _normalise_lang(lang: str | None) -> str:
    return lang if lang in TRANSLATIONS else "ar"


def t(lang: str | None, key: str, **kwargs: object) -> str:
    """Translate a key, falling back to English and finally the key itself."""
    language = _normalise_lang(lang)
    text = TRANSLATIONS[language].get(key)
    if text is None:
        text = TRANSLATIONS["en"].get(key, key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return text


def language_name(lang: str | None) -> str:
    return LANGUAGE_NAMES.get(_normalise_lang(lang), "العربية")
