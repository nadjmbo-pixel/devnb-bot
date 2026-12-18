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
            "/ai — محادثة الذكاء الاصطناعي\n"
            "/models — اختيار مزود/نموذج AI\n"
            "/status — حالة النظام\n"
            "/cancel — الخروج من الوضع الحالي أو إلغاء مهمة\n"
            "/admin — لوحة الإدارة (للمالك فقط)\n\n"
            "<b>أوامر المطور (للمالك):</b>\n"
            "/code — وكيل OpenCode\n"
            "/projects — إدارة المشاريع\n"
            "/tasks — قائمة المهام\n\n"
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
        "chat_info": "💬 البوت صامت حاليًا. اضغط /start لعرض القائمة.",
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
            "🌐 اللغة: {language}\n"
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
        # --------------------------------------------------- featured file
        "btn_featured_file": "📎 الملف المرفق",
        "file_set_prompt": "أرسل الآن صورة أو مستندًا ليتم حفظه كملف مرفق يُعرض للمستخدمين.",
        "file_set_done": "✅ تم حفظ الملف <b>{name}</b> كملف مرفق.",
        "file_send_document": "الرجاء إرسال صورة أو مستند فقط.",
        "file_removed": "🗑 تم إزالة الملف المرفق.",
        "file_not_set": "لا يوجد ملف مرفق بعد.",
        # ----------------------------------------------------------- status
        "banned": "⛔ تم حظرك من استخدام هذا البوت.",
        "maintenance": "🛠 البوت في وضع الصيانة حاليًا. يرجى المحاولة لاحقًا.",
        "chat_disabled": "💤 الدردشة النصية معطّلة حاليًا.",
        "error_generic": "⚠️ حدث خطأ غير متوقع. تم تسجيله وسيتم مراجعته.",
        "admin_denied": "⛔ هذا الأمر متاح لمدير البوت فقط.",
        "admin_denied_short": "غير مصرّح.",
        # --------------------------------------------------- custom buttons
        "btn_list_title": "🔘 الأزرار المخصصة ({count} زر)\n\nاختر زرًا لعرض محتواه، أو أضف زرًا جديدًا.",
        "btn_add_new": "➕ إضافة زر جديد",
        "btn_add_label_prompt": "أرسل نص الزر الذي سيظهر للمستخدمين:",
        "btn_add_text_prompt": "أرسل الآن نص الرد الذي سيظهر عند الضغط على الزر:",
        "btn_added": "✅ تم إضافة الزر بنجاح.",
        "btn_edit_label_prompt": "أرسل النص الجديد للزر:",
        "btn_updated": "✅ تم تحديث الزر بنجاح.",
        "btn_removed": "🗑 تم حذف الزر.",
        "btn_not_found": "الزر غير موجود.",
        "btn_invalid_id": "معرف الزر غير صالح.",
        "btn_empty_label": "نص الزر لا يمكن أن يكون فارغًا.",
        "btn_back_dev": "🔙 لوحة المطور",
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
        # ------------------------------------------------- phase 2: buttons
        "btn_ai": "🤖 محادثة AI",
        "btn_developer": "🧑‍💻 لوحة المطور",
        "btn_custom_buttons": "🔘 الأزرار المخصصة",
        "btn_opencode": "🛠 OpenCode",
        "btn_projects": "📁 المشاريع",
        "btn_tasks": "📋 المهام",
        "btn_models": "🧠 النماذج",
        "btn_status": "📊 الحالة",
        "btn_new_chat": "🆕 محادثة جديدة",
        "btn_provider": "🔌 المزود",
        "btn_model": "🧠 النموذج",
        "btn_exit": "🚪 خروج",
        "btn_add_project": "➕ إضافة مشروع",
        "btn_use_project": "✅ استخدم هذا المشروع",
        "btn_active_project": "✅ المشروع النشط",
        "btn_remove": "🗑 إزالة",
        "btn_run": "▶️ تنفيذ",
        "btn_cancel_task": "🛑 إلغاء المهمة",
        "btn_retry": "🔁 إعادة المحاولة",
        "btn_refresh": "🔄 تحديث",
        "btn_confirm": "✅ تأكيد",
        "btn_deny": "✖️ إلغاء",
        "btn_back_dev": "🔙 لوحة المطور",
        # ------------------------------------------------- custom buttons builder
        "btn_custom_buttons": "🔘 الأزرار المخصصة",
        "draft_empty": "المسودة فارغة. أضف أزرارًا أولًا.",
        "draft_title": "📋 مسودة الأزرار ({count} زر):",
        "draft_add_button": "➕ إضافة زر",
        "draft_add_option": "➕ إضافة خيار",
        "draft_select_option": "اختر الزر لإضافة خيار له",
        "draft_confirm": "✅ تأكيد ونشر",
        "draft_cancel": "🗑 إلغاء المسودة",
        "draft_start_new": "ابدأ مسودة جديدة",
        "draft_no_buttons": "لا توجد أزرار في المسودة.",
        "draft_not_found": "العنصر غير موجود.",
        "draft_choose_button": "اختر الزر الذي تريد إضافة خيار له:",
        "draft_add_label_prompt": "أرسل اسم الزر الذي سيظهر للمستخدمين:",
        "draft_edit_label_prompt": "أرسل الاسم الجديد للزر:",
        "draft_add_text_prompt": "أرسل نص الرد الذي سيظهر عند الضغط على الزر:",
        "draft_send_file_prompt": "أرسل صورة أو ملفًا لإرفاقه (أو أرسل أي نص لتخطي):",
        "draft_file_saved": "✅ تم حفظ الملف.",
        "draft_add_option_label_prompt": "أرسل اسم الخيار:",
        "draft_add_option_text_prompt": "أرسل نص الرد للخيار:",
        "draft_file_attached": "مرفق ملف مع هذا الزر.",
        "draft_options_list": "الخيارات الفرعية:",
        "draft_options_title": "الخيارات الفرعية",
        "draft_edit_text": "✏️ تعديل النص",
        "draft_edit_file": "📎 تعديل الملف",
        "draft_delete_option": "🗑 حذف الخيار",
        "draft_button_updated": "✅ تم تحديث الزر.",
        "draft_option_added": "✅ تم إضافة الخيار.",
        "draft_option_updated": "✅ تم تحديث الخيار.",
        "draft_button_removed": "🗑 تم حذف الزر.",
        "draft_label_updated": "✅ تم تحديث اسم الزر.",
        "draft_empty_label": "الاسم لا يمكن أن يكون فارغًا.",
        "live_buttons_title": "📁 الأزرار المنشورة ({count} زر)",
        "draft_confirmed": "✅ تم نشر الأزرار وأصبحت ظاهرة للمستخدمين.",
        "draft_cancelled": "🗑 تم إلغاء المسودة.",
        # --------------------------------------------------------- library
        "lib_title": "📚 <b>مكتبة الروايات</b>\n\nأهلاً بك في مكتبة تضم {count} رواية و كتاباً. اختر ما تريد تصفّحه:",
        "lib_famous": "⭐ الأكثر شهرة",
        "lib_categories": "🗂️ التصنيفات",
        "lib_all": "📖 كل الكتب",
        "lib_search": "🔍 بحث",
        "lib_choose_category": "🗂️ اختر تصنيفاً:",
        "lib_search_prompt": "🔍 أرسل اسم الرواية أو الكاتب للبحث:",
        "lib_search_empty": "الرجاء إرسال كلمة للبحث.",
        "lib_results": "🔍 نتائج البحث عن «{query}» ({count}):",
        "lib_no_results": "لم أجد نتائج لـ «{query}». جرّب كلمة أخرى.",
        "lib_page": "صفحة {page} من {pages}",
        "lib_not_found": "الكتاب غير موجود.",
        "lib_download": "📥 تحميل الكتاب",
        "lib_read_buy": "🔗 اقرأ أو اشترِ",
        "lib_attach_file": "📎 إرفاق ملف (مدير)",
        "lib_send_file_prompt": "أرسل الآن ملف PDF أو صورة لإرفاقه بالكتاب:",
        "lib_file_saved": "✅ تم حفظ الملف في الكتاب.",
        "lib_no_file": "📄 لا تتوفر نسخة قابلة للتحميل لهذا الكتاب حالياً. استخدم رابط القراءة أو الشراء.",
        "book_no_file": "📄 لا توجد نسخة قابلة للتحميل حالياً.",
        "lib_add_book": "➕ إضافة كتاب",
        "lib_edit_card": "✏️ تعديل البطاقة",
        "lib_edit_title_header": "✏️ تحرير: <b>{title}</b>\n\nاختر ما تريد تعديله:",
        "lib_edit_title": "✏️ الاسم",
        "lib_edit_author": "✏️ المؤلف",
        "lib_edit_description": "✏️ الوصف",
        "lib_edit_category": "✏️ التصنيف",
        "lib_edit_year": "📅 السنة",
        "lib_edit_pages": "📄 الصفحات",
        "lib_edit_rating": "⭐ التقييم",
        "lib_edit_famous": "⭐ الشهرة (0/1)",
        "lib_edit_readurl": "🔗 رابط القراءة",
        "lib_edit_cover": "🖼️ رابط الغلاف",
        "lib_clear_file": "🗑 مسح الملف",
        "lib_delete_book": "🗑 حذف الكتاب",
        "lib_delete_confirm": "⚠️ حذف <b>{title}</b>؟ لا يمكن التراجع.",
        "lib_book_deleted": "🗑 تم حذف الكتاب.",
        "lib_file_cleared": "🗑 تم مسح الملف.",
        "lib_edit_send_value": "أرسل القيمة الجديدة لـ <code>{field}</code>:",
        "lib_field_saved": "✅ تم حفظ {field}: {value}",
        "lib_invalid_number": "⚠️ أرسل رقماً صحيحاً.",
        "lib_delete_all": "🗑 حذف كل الكتب",
        "lib_delete_all_confirm": "⚠️ حذف جميع الكتب ({count})؟ لا يمكن التراجع.",
        "lib_deleted_all": "🗑 تم حذف {count} كتاباً.",
        "lib_new_title": "أرسل اسم الكتاب الجديد:",
        "lib_new_author": "أرسل اسم المؤلف:",
        "lib_new_description": "أرسل وصف الكتاب:",
        "lib_new_category": "اختر تصنيف الكتاب:",
        "lib_new_year": "أرسل سنة النشر (أو اكتب 0):",
        "lib_new_pages": "أرسل عدد الصفحات (أو 0):",
        "lib_new_rating": "أرسل التقييم (مثلاً 4.5):",
        "lib_new_saved": "✅ تمت إضافة الكتاب «{title}» بنجاح.",
        "lib_new_quick": "أرسل اسم الكتاب الآن (يمكنك إضافة المؤلف بعد علامة | مثلاً: ثلاثية غرناطة | رضوى عاشور). سيُحفظ فوراً ويمكنك تعديل التفاصيل لاحقاً من «تعديل البطاقة».",
        "lib_upload_books": "📤 رفع كتب",
        "lib_process_books": "🧠 حلّل وأضف الكتب",
        "lib_upload_prompt": "أرسل الآن كل ملفات الكتب من جهازك (PDF/صور) واحدة تلو الأخرى. سيتم حفظها في صندوق الرفع الخاص بك ({count} ملفات بانتظار التحليل).",
        "lib_upload_saved": "✅ تم حفظ الملف في صندوق الرفع ({count} ملفات بانتظار التحليل).",
        "lib_no_pending": "لا توجد ملفات بانتظار التحليل.",
        "lib_processed": "✅ تم تحليل وإضافة {count} كتاباً تلقائياً.",
        "draft_edit_text_prompt": "أرسل النص الجديد:",
        "draft_edit_option_text_prompt": "أرسل النص الجديد للخيار:",
        "draft_file_skipped": "تم التخطي بدون ملف.",
        "draft_need_text": "أرسل نصًا أولًا.",
        "draft_option_removed": "🗑 تم حذف الخيار.",
        "draft_published": "📁 الأزرار المنشورة",
        "btn_back_ai": "🔙 لوحة AI",
        "btn_back_projects": "🔙 المشاريع",
        "btn_back_tasks": "🔙 المهام",
        "btn_all": "الكل",
        "btn_view_task": "📋 تفاصيل المهمة",
        "btn_open_project": "📁 المشروع",
        "btn_send_task": "🚀 إرسال المهمة",
        # ------------------------------------------------- phase 2: dashboard
        "dash_title": (
            "🧑‍💻 <b>لوحة المطور</b>\n\n"
            "الذكاء الاصطناعي وOpenCode والمشاريع والمهام في مكان واحد."
        ),
        "dash_opencode_line": "OpenCode: {state}",
        "dash_active_project": "المشروع النشط: <b>{name}</b>",
        "dash_no_project": "لا يوجد مشروع نشط. أضف مشروعًا من قسم المشاريع.",
        # ------------------------------------------------------- phase 2: AI
        "ai_title": (
            "🤖 <b>محادثة AI</b>\n\n"
            "المزود: <b>{provider}</b>\n"
            "النموذج: <code>{model}</code>\n"
            "رسائل السياق: {history}\n\n"
            "أرسل رسالتك الآن، أو اضغط /cancel للخروج."
        ),
        "ai_not_configured": (
            "⚠️ لا يوجد مزود ذكاء اصطناعي مُهيّأ بعد.\n\n"
            "أضف أحد المفاتيح التالية إلى <code>.env</code> ثم أعد التشغيل:\n"
            "<code>OPENAI_API_KEY</code>\n"
            "<code>ANTHROPIC_API_KEY</code>\n"
            "<code>GOOGLE_API_KEY</code>\n\n"
            "أو أضف مزودًا متوافقًا مع OpenAI عبر <code>AI_COMPATIBLE_PROVIDERS</code>."
        ),
        "ai_enter_message": "✍️ أرسل رسالتك الآن. /cancel للخروج.",
        "ai_thinking": "⏳ أفكر...",
        "ai_reply_header": "🤖 {provider} · {model}\n\n{text}",
        "ai_error_not_configured": "⚠️ الذكاء الاصطناعي غير مُهيّأ. أضف مفتاح API إلى .env.",
        "ai_disabled": "المساعد الذكي معطّل من الإدارة.",
        "ai_error_auth": "🔑 المزود رفض مفتاح API. تحقق من المفتاح في .env.",
        "ai_error_rate": "⏳ تم بلوغ حد الطلبات. حاول بعد قليل.",
        "ai_error_network": "🌐 تعذّر الوصول إلى مزود الذكاء الاصطناعي. تحقق من الاتصال.",
        "ai_error_timeout": "⌛ استغرق المزود وقتًا طويلًا. حاول مرة أخرى.",
        "ai_error_generic": "❌ خطأ في الذكاء الاصطناعي: {error}",
        "ai_cleared": "🧹 تم مسح المحادثة.",
        "ai_providers_title": (
            "🔌 <b>مزودو الذكاء الاصطناعي</b>\n\n"
            "اختر مزودًا. المزودون المقفلون 🔒 يحتاجون مفتاح API في .env."
        ),
        "ai_provider_saved": "✅ المزود: {provider}",
        "ai_provider_unconfigured": "⚠️ {provider} لا يملك مفتاح API في .env.",
        "ai_models_title": (
            "🧠 <b>نماذج {provider}</b>\n\n"
            "الحالي: <code>{current}</code>"
        ),
        "ai_model_saved": "✅ النموذج: {model}",
        "ai_model_usage": "لاستخدام نموذج مخصص: /models provider model",
        "ai_history_line": "السياق: {count} رسالة",
        "ai_file_added": "📎 أُضيف محتوى الملف: {name} ({chars} حرفًا)",
        "ai_file_unsupported": "⚠️ نوع هذا الملف غير مدعوم في محادثة AI.",
        "ai_file_too_large": "⚠️ الملف كبير جدًا (الحد {size}).",
        "ai_vision_unsupported": "🖼️ تحليل الصور غير مفعّل حاليًا. أرسل نصًا أو ملفًا نصيًا.",
        # ------------------------------------------------- phase 2: OpenCode
        "oc_title": (
            "🛠 <b>وكيل OpenCode</b>\n\n"
            "المشروع: <b>{project}</b>\n"
            "المسار: <code>{path}</code>\n\n"
            "أرسل المهمة كرسالة عادية، أو استخدم /code ثم نص المهمة."
        ),
        "oc_no_project": "📁 لا يوجد مشروع نشط. افتح المشاريع واختر مشروعًا أولًا.",
        "oc_disabled": "🛠 وكيل OpenCode معطّل من الإدارة.",
        "oc_enter_task": "✍️ أرسل المهمة الآن. سأضعها في القائمة وأرسل التقدم هنا. /cancel للإيقاف.",
        "oc_task_queued": "📥 المهمة #{id} في القائمة للمشروع <b>{project}</b>.",
        "oc_task_started": "▶️ بدأت المهمة #{id} على <b>{project}</b>.",
        "oc_task_progress": (
            "⏳ المهمة #{id} · {elapsed} ثانية\n"
            "المشروع: {project}\n"
            "الأدوات: {tools}"
        ),
        "oc_task_done": "✅ انتهت المهمة #{id} في {duration} ثانية.\n\n{result}",
        "oc_task_failed": "❌ فشلت المهمة #{id}.\n\n{error}",
        "oc_task_cancelled": "🛑 أُلغيت المهمة #{id}.",
        "oc_task_retry": "🔁 فشلت المهمة #{id}، إعادة المحاولة ({attempt}/{max})...",
        "oc_cancelled": "🛑 تم الإلغاء.",
        "cancel_nothing": "لا يوجد شيء لإلغاؤه.",
        "cancel_done": "✅ خرجت من الوضع الحالي.",
        "oc_unavailable": "⚠️ OpenCode غير متاح. تحقق من OPENCODE_URL في .env.",
        "oc_auth_error": "🔑 OpenCode رفض بيانات الدخول. تحقق من OPENCODE_USERNAME/PASSWORD.",
        "oc_timeout": "⌛ انتهت مهلة المهمة.",
        "oc_empty": "⚠️ انتهى الوكيل دون رد نصي.",
        "oc_path_error": "⚠️ مسار المشروع غير مسموح أو غير موجود.",
        # ------------------------------------------------- phase 2: projects
        "proj_title": "📁 <b>المشاريع</b>\n\n{count} مشروعًا مسجلًا. النشط: {active}",
        "proj_empty": "📁 لا توجد مشاريع بعد. اضغط «إضافة مشروع».",
        "proj_line": "{icon} <b>{name}</b> — <code>{path}</code>",
        "proj_add_prompt": (
            "📁 أرسل المسار الكامل لمجلد المشروع.\n\n"
            "المسارات المسموحة:\n{roots}\n\n"
            "مثال: <code>/root/projects/my_app</code>\n"
            "/cancel للإيقاف."
        ),
        "proj_added": "✅ أُضيف المشروع <b>{name}</b> وتم اختياره.",
        "proj_invalid": "⚠️ مسار غير صالح: {reason}",
        "proj_reason_outside": "خارج المسارات المسموحة",
        "proj_reason_missing": "المجلد غير موجود",
        "proj_reason_not_dir": "ليس مجلدًا",
        "proj_reason_sensitive": "هذا المجلد محمي",
        "proj_reason_absolute": "يجب أن يكون المسار مطلقًا",
        "proj_reason_root": "اختر مجلدًا داخل الجذر المسموح، لا الجذر نفسه",
        "proj_reason_duplicate": "هذا المشروع مسجل مسبقًا",
        "proj_reason_name": "اسم المشروع غير صالح",
        "proj_not_found": "المشروع غير موجود.",
        "proj_details": (
            "📁 <b>{name}</b>\n"
            "المسار: <code>{path}</code>\n"
            "Git: {git}\n"
            "آخر تعديل: {commit}\n"
            "التغييرات: {changes}\n"
            "نشط: {active}\n"
            "جلسة OpenCode: <code>{session}</code>"
        ),
        "proj_active_set": "✅ المشروع النشط: {name}",
        "proj_removed": "🗑 أُزيل المشروع <b>{name}</b> من القائمة. لم تُحذف أي ملفات.",
        "proj_delete_confirm": "⚠️ إزالة <b>{name}</b> من القائمة؟ لن تُحذف الملفات من القرص.",
        "proj_no_git": "ليس مستودع Git",
        "proj_git_yes": "نعم",
        "proj_git_changes": "{count} ملفًا متغيرًا",
        "proj_add_usage": "الاستخدام: /projects add <name> <path>",
        # ---------------------------------------------------- phase 2: tasks
        "tasks_title": "📋 <b>المهام</b>\n\n{counts}\n\nالفلتر: {filter}",
        "tasks_empty": "لا توجد مهام في هذا الفلتر.",
        "tasks_line": "{icon} #{id} · {project} · {status} · {date}",
        "tasks_view": (
            "📋 <b>المهمة #{id}</b>\n"
            "المشروع: {project}\n"
            "الحالة: {status}\n"
            "المحاولات: {attempts}/{max}\n"
            "أُنشئت: {created}\n\n"
            "<b>المطلوب:</b>\n{prompt}\n\n"
            "<b>النتيجة:</b>\n{result}"
        ),
        "tasks_result_empty": "—",
        "tasks_error_line": "\n\n<b>الخطأ:</b>\n{error}",
        "tasks_not_found": "المهمة غير موجودة.",
        "tasks_cancelled": "🛑 أُلغيت المهمة #{id}.",
        "tasks_retried": "🔁 أُعيدت المهمة #{id} إلى القائمة.",
        "tasks_cannot_cancel": "لا يمكن إلغاء هذه المهمة.",
        "tasks_cannot_retry": "لا يمكن إعادة هذه المهمة.",
        "task_status_queued": "في الانتظار",
        "task_status_running": "قيد التنفيذ",
        "task_status_completed": "مكتملة",
        "task_status_failed": "فاشلة",
        "task_status_cancelled": "ملغاة",
        "tasks_counts": "انتظار: {queued} · تنفيذ: {running} · مكتملة: {completed} · فاشلة: {failed}",
        # --------------------------------------------------- phase 2: models
        "models_title": (
            "🧠 <b>النماذج</b>\n\n"
            "مزود AI: <b>{provider}</b>\n"
            "نموذج AI: <code>{model}</code>\n\n"
            "المزودون المهيأون: {configured}\n"
            "نماذج OpenCode: {oc_count}"
        ),
        "models_usage": "لتحديد نموذج مخصص: /models <provider> <model>",
        "models_provider_saved": "✅ المزود: {provider}",
        "models_unknown": "مزود غير معروف: {name}",
        "models_no_oc": "OpenCode غير متاح.",
        "models_configured_line": "{count} مزودًا",
        "models_not_configured": "لا يوجد مزود مهيأ",
        # --------------------------------------------------- phase 2: status
        "status_title": (
            "📊 <b>حالة النظام</b>\n\n"
            "الإصدار: {version}\n"
            "مدة التشغيل: {uptime}\n"
            "المستخدمون: {users}\n"
            "قاعدة البيانات: {db_size}\n"
            "المهام: {tasks}\n"
            "الذكاء الاصطناعي: {ai}\n"
            "OpenCode: {opencode}\n"
            "المسارات المسموحة: {roots}"
        ),
        "status_public_title": (
            "📊 <b>حالة النظام</b>\n\n"
            "الإصدار: {version}\n"
            "مدة التشغيل: {uptime}\n"
            "الذكاء الاصطناعي: {ai}"
        ),
        "status_ai_ready": "{count} مزودًا مهيأ",
        "status_ai_none": "غير مهيأ",
        "status_oc_ready": "متاح · v{version} · {models} نموذجًا",
        "status_oc_down": "غير متاح",
        "status_oc_disabled": "معطّل",
        # --------------------------------------------------- phase 2: features
        "feature_ai_enabled": "المساعد الذكي",
        "feature_opencode_enabled": "وكيل OpenCode",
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
            "/ai — AI assistant chat\n"
            "/models — choose the AI provider and model\n"
            "/status — system status\n"
            "/cancel — leave the current mode or cancel a task\n"
            "/admin — admin panel (owner only)\n\n"
            "<b>Developer commands (owner):</b>\n"
            "/code — OpenCode agent\n"
            "/projects — project registry\n"
            "/tasks — task queue\n\n"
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
        "chat_info": "💬 The bot is currently silent. Press /start to see the menu.",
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
            "🌐 Language: {language}\n"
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
        # --------------------------------------------------- featured file
        "btn_featured_file": "📎 Featured file",
        "file_set_prompt": "Send a photo or document now to save it as the featured file shown to users.",
        "file_set_done": "✅ File <b>{name}</b> saved as the featured file.",
        "file_send_document": "Please send only a photo or a document.",
        "file_removed": "🗑 Featured file removed.",
        "file_not_set": "No featured file set yet.",
        # ----------------------------------------------------------- status
        "banned": "⛔ You have been banned from using this bot.",
        "maintenance": "🛠 The bot is in maintenance mode. Please try again later.",
        "chat_disabled": "💤 Text chat is disabled right now.",
        "error_generic": "⚠️ An unexpected error occurred. It was logged for review.",
        "admin_denied": "⛔ This command is available to the bot administrator only.",
        "admin_denied_short": "Not authorised.",
        # --------------------------------------------------- custom buttons
        "btn_list_title": "🔘 Custom buttons ({count} buttons)\n\nPress a button to view its content, or add a new one.",
        "btn_add_new": "➕ Add new button",
        "btn_add_label_prompt": "Send the button label that will be shown to users:",
        "btn_add_text_prompt": "Send now the reply text that will appear when the button is pressed:",
        "btn_added": "✅ Button added successfully.",
        "btn_edit_label_prompt": "Send the new button text:",
        "btn_updated": "✅ Button updated successfully.",
        "btn_removed": "🗑 Button removed.",
        "btn_not_found": "Button not found.",
        "btn_invalid_id": "Invalid button ID.",
        "btn_empty_label": "Button label cannot be empty.",
        "btn_back_dev": "🔙 Developer panel",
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
        # ------------------------------------------------- phase 2: buttons
        "btn_ai": "🤖 AI Chat",
        "btn_developer": "🧑‍💻 Developer",
        "btn_custom_buttons": "🔘 Custom buttons",
        "btn_opencode": "🛠 OpenCode",
        "btn_projects": "📁 Projects",
        "btn_tasks": "📋 Tasks",
        "btn_models": "🧠 Models",
        "btn_status": "📊 Status",
        "btn_new_chat": "🆕 New chat",
        "btn_provider": "🔌 Provider",
        "btn_model": "🧠 Model",
        "btn_exit": "🚪 Exit",
        "btn_add_project": "➕ Add project",
        "btn_use_project": "✅ Use this project",
        "btn_active_project": "✅ Active project",
        "btn_remove": "🗑 Remove",
        "btn_run": "▶️ Run",
        "btn_cancel_task": "🛑 Cancel task",
        "btn_retry": "🔁 Retry",
        "btn_refresh": "🔄 Refresh",
        "btn_confirm": "✅ Confirm",
        "btn_deny": "✖️ Cancel",
        "btn_back_dev": "🔙 Developer panel",
        # ------------------------------------------------- custom buttons builder
        "btn_custom_buttons": "🔘 Custom buttons",
        "draft_empty": "The draft is empty. Add buttons first.",
        "draft_title": "📋 Button draft ({count} buttons):",
        "draft_add_button": "➕ Add button",
        "draft_add_option": "➕ Add option",
        "draft_select_option": "Choose the button to add an option to",
        "draft_confirm": "✅ Confirm and publish",
        "draft_cancel": "🗑 Cancel draft",
        "draft_start_new": "Start new draft",
        "draft_no_buttons": "No buttons in the draft.",
        "draft_not_found": "Item not found.",
        "draft_choose_button": "Choose the button to add an option to:",
        "draft_add_label_prompt": "Send the button label that will be shown to users:",
        "draft_edit_label_prompt": "Send the new button name:",
        "draft_add_text_prompt": "Send the reply text shown when the button is pressed:",
        "draft_send_file_prompt": "Send a photo or document to attach (or send any text to skip):",
        "draft_file_saved": "✅ File saved.",
        "draft_add_option_label_prompt": "Send the option name:",
        "draft_add_option_text_prompt": "Send the reply text for the option:",
        "draft_file_attached": "A file is attached to this button.",
        "draft_options_list": "Sub-options:",
        "draft_options_title": "Sub-options",
        "draft_edit_text": "✏️ Edit text",
        "draft_edit_file": "📎 Edit file",
        "draft_delete_option": "🗑 Delete option",
        "draft_button_updated": "✅ Button updated.",
        "draft_option_added": "✅ Option added.",
        "draft_option_updated": "✅ Option updated.",
        "draft_button_removed": "🗑 Button removed.",
        "draft_label_updated": "✅ Button name updated.",
        "draft_empty_label": "Name cannot be empty.",
        "live_buttons_title": "📁 Published buttons ({count} buttons)",
        "draft_confirmed": "✅ Buttons published and visible to users.",
        "draft_cancelled": "🗑 Draft cancelled.",
        # --------------------------------------------------------- library
        "lib_title": "📚 <b>Novel Library</b>\n\nWelcome to a library of {count} novels and books. Choose what to browse:",
        "lib_famous": "⭐ Most famous",
        "lib_categories": "🗂️ Categories",
        "lib_all": "📖 All books",
        "lib_search": "🔍 Search",
        "lib_choose_category": "🗂️ Choose a category:",
        "lib_search_prompt": "🔍 Send a novel or author name to search:",
        "lib_search_empty": "Please send a word to search.",
        "lib_results": "🔍 Results for \"{query}\" ({count}):",
        "lib_no_results": "No results for \"{query}\". Try another word.",
        "lib_page": "Page {page} of {pages}",
        "lib_not_found": "Book not found.",
        "lib_download": "📥 Download book",
        "lib_read_buy": "🔗 Read or buy",
        "lib_attach_file": "📎 Attach file (admin)",
        "lib_send_file_prompt": "Send a PDF or photo to attach to the book:",
        "lib_file_saved": "✅ File saved to the book.",
        "lib_no_file": "📄 No downloadable copy is available for this book yet. Use the read/buy link.",
        "book_no_file": "📄 No downloadable copy available yet.",
        "lib_add_book": "➕ Add book",
        "lib_edit_card": "✏️ Edit card",
        "lib_edit_title_header": "✏️ Editing: <b>{title}</b>\n\nChoose what to edit:",
        "lib_edit_title": "✏️ Title",
        "lib_edit_author": "✏️ Author",
        "lib_edit_description": "✏️ Description",
        "lib_edit_category": "✏️ Category",
        "lib_edit_year": "📅 Year",
        "lib_edit_pages": "📄 Pages",
        "lib_edit_rating": "⭐ Rating",
        "lib_edit_famous": "⭐ Famous (0/1)",
        "lib_edit_readurl": "🔗 Read URL",
        "lib_edit_cover": "🖼️ Cover URL",
        "lib_clear_file": "🗑 Clear file",
        "lib_delete_book": "🗑 Delete book",
        "lib_delete_confirm": "⚠️ Delete <b>{title}</b>? This cannot be undone.",
        "lib_book_deleted": "🗑 Book deleted.",
        "lib_file_cleared": "🗑 File cleared.",
        "lib_edit_send_value": "Send the new value for <code>{field}</code>:",
        "lib_field_saved": "✅ Saved {field}: {value}",
        "lib_invalid_number": "⚠️ Please send a valid number.",
        "lib_delete_all": "🗑 Delete all books",
        "lib_delete_all_confirm": "⚠️ Delete all {count} books? This cannot be undone.",
        "lib_deleted_all": "🗑 Deleted {count} books.",
        "lib_new_title": "Send the new book title:",
        "lib_new_author": "Send the author name:",
        "lib_new_description": "Send the book description:",
        "lib_new_category": "Choose the book category:",
        "lib_new_year": "Send the publication year (or 0):",
        "lib_new_pages": "Send the page count (or 0):",
        "lib_new_rating": "Send the rating (e.g. 4.5):",
        "lib_new_saved": "✅ Book \"{title}\" added successfully.",
        "lib_new_quick": "Send the book title now (you may add the author after a | e.g. Granada Trilogy | Radwa Ashour). It will be saved instantly; edit details later from \"Edit card\".",
        "lib_upload_books": "📤 Upload books",
        "lib_process_books": "🧠 Analyze & add books",
        "lib_upload_prompt": "Send all your book files from your device (PDF/photos) one by one. They will be saved in your upload inbox ({count} files awaiting analysis).",
        "lib_upload_saved": "✅ File saved to upload inbox ({count} files awaiting analysis).",
        "lib_no_pending": "No files awaiting analysis.",
        "lib_processed": "✅ Analyzed and added {count} books automatically.",
        "draft_edit_text_prompt": "Send the new text:",
        "draft_edit_option_text_prompt": "Send the new option text:",
        "draft_file_skipped": "Skipped without a file.",
        "draft_need_text": "Please send text first.",
        "draft_option_removed": "🗑 Option removed.",
        "draft_published": "📁 Published buttons",
        "btn_back_ai": "🔙 AI panel",
        "btn_back_projects": "🔙 Projects",
        "btn_back_tasks": "🔙 Tasks",
        "btn_all": "All",
        "btn_view_task": "📋 Task details",
        "btn_open_project": "📁 Project",
        "btn_send_task": "🚀 Send task",
        # ------------------------------------------------- phase 2: dashboard
        "dash_title": (
            "🧑‍💻 <b>Developer dashboard</b>\n\n"
            "AI, OpenCode, projects and tasks in one place."
        ),
        "dash_opencode_line": "OpenCode: {state}",
        "dash_active_project": "Active project: <b>{name}</b>",
        "dash_no_project": "No active project. Add one from Projects.",
        # ------------------------------------------------------- phase 2: AI
        "ai_title": (
            "🤖 <b>AI Chat</b>\n\n"
            "Provider: <b>{provider}</b>\n"
            "Model: <code>{model}</code>\n"
            "Context messages: {history}\n\n"
            "Send your message now, or press /cancel to exit."
        ),
        "ai_not_configured": (
            "⚠️ No AI provider is configured yet.\n\n"
            "Add one of these keys to <code>.env</code> and restart:\n"
            "<code>OPENAI_API_KEY</code>\n"
            "<code>ANTHROPIC_API_KEY</code>\n"
            "<code>GOOGLE_API_KEY</code>\n\n"
            "Or define an OpenAI-compatible provider with "
            "<code>AI_COMPATIBLE_PROVIDERS</code>."
        ),
        "ai_enter_message": "✍️ Send your message now. /cancel to exit.",
        "ai_thinking": "⏳ Thinking...",
        "ai_reply_header": "🤖 {provider} · {model}\n\n{text}",
        "ai_error_not_configured": "⚠️ AI is not configured. Add an API key to .env.",
        "ai_disabled": "AI assistant is disabled by admin.",
        "ai_error_auth": "🔑 The provider rejected the API key. Check the key in .env.",
        "ai_error_rate": "⏳ Rate limit reached. Try again in a moment.",
        "ai_error_network": "🌐 Could not reach the AI provider. Check the connection.",
        "ai_error_timeout": "⌛ The AI provider took too long. Try again.",
        "ai_error_generic": "❌ AI error: {error}",
        "ai_cleared": "🧹 Conversation cleared.",
        "ai_providers_title": (
            "🔌 <b>AI providers</b>\n\n"
            "Choose a provider. Locked providers 🔒 need an API key in .env."
        ),
        "ai_provider_saved": "✅ Provider: {provider}",
        "ai_provider_unconfigured": "⚠️ {provider} has no API key in .env.",
        "ai_models_title": (
            "🧠 <b>{provider} models</b>\n\n"
            "Current: <code>{current}</code>"
        ),
        "ai_model_saved": "✅ Model: {model}",
        "ai_model_usage": "To use a custom model: /models provider model",
        "ai_history_line": "Context: {count} messages",
        "ai_file_added": "📎 Added file content: {name} ({chars} chars)",
        "ai_file_unsupported": "⚠️ This file type is not supported by AI chat.",
        "ai_file_too_large": "⚠️ The file is too large (limit {size}).",
        "ai_vision_unsupported": "🖼️ Image analysis is not enabled yet. Send text or a text file.",
        # ------------------------------------------------- phase 2: OpenCode
        "oc_title": (
            "🛠 <b>OpenCode Agent</b>\n\n"
            "Project: <b>{project}</b>\n"
            "Path: <code>{path}</code>\n\n"
            "Send the task as a normal message, or use /code followed by the task."
        ),
        "oc_no_project": "📁 No active project. Open Projects and choose one first.",
        "oc_disabled": "🛠 The OpenCode agent is disabled by the admin.",
        "oc_enter_task": "✍️ Send the task now. I will queue it and report progress here. /cancel to stop.",
        "oc_task_queued": "📥 Task #{id} queued for <b>{project}</b>.",
        "oc_task_started": "▶️ Task #{id} started on <b>{project}</b>.",
        "oc_task_progress": (
            "⏳ Task #{id} · {elapsed}s\n"
            "Project: {project}\n"
            "Tools: {tools}"
        ),
        "oc_task_done": "✅ Task #{id} finished in {duration}s.\n\n{result}",
        "oc_task_failed": "❌ Task #{id} failed.\n\n{error}",
        "oc_task_cancelled": "🛑 Task #{id} cancelled.",
        "oc_task_retry": "🔁 Task #{id} failed, retrying ({attempt}/{max})...",
        "oc_cancelled": "🛑 Cancelled.",
        "cancel_nothing": "Nothing to cancel.",
        "cancel_done": "✅ Left the current mode.",
        "oc_unavailable": "⚠️ OpenCode is not reachable. Check OPENCODE_URL in .env.",
        "oc_auth_error": "🔑 OpenCode rejected the credentials. Check OPENCODE_USERNAME/PASSWORD.",
        "oc_timeout": "⌛ The task timed out.",
        "oc_empty": "⚠️ The agent finished without a text reply.",
        "oc_path_error": "⚠️ The project path is not allowed or missing.",
        # ------------------------------------------------- phase 2: projects
        "proj_title": "📁 <b>Projects</b>\n\n{count} registered. Active: {active}",
        "proj_empty": "📁 No projects yet. Press Add project.",
        "proj_line": "{icon} <b>{name}</b> — <code>{path}</code>",
        "proj_add_prompt": (
            "📁 Send the absolute path of the project folder.\n\n"
            "Allowed roots:\n{roots}\n\n"
            "Example: <code>/root/projects/my_app</code>\n"
            "/cancel to stop."
        ),
        "proj_added": "✅ Project <b>{name}</b> added and selected.",
        "proj_invalid": "⚠️ Invalid path: {reason}",
        "proj_reason_outside": "outside the allowed roots",
        "proj_reason_missing": "the folder does not exist",
        "proj_reason_not_dir": "it is not a folder",
        "proj_reason_sensitive": "this folder is protected",
        "proj_reason_absolute": "the path must be absolute",
        "proj_reason_root": "choose a folder inside the allowed root, not the root itself",
        "proj_reason_duplicate": "this project is already registered",
        "proj_reason_name": "invalid project name",
        "proj_not_found": "Project not found.",
        "proj_details": (
            "📁 <b>{name}</b>\n"
            "Path: <code>{path}</code>\n"
            "Git: {git}\n"
            "Last commit: {commit}\n"
            "Changes: {changes}\n"
            "Active: {active}\n"
            "OpenCode session: <code>{session}</code>"
        ),
        "proj_active_set": "✅ Active project: {name}",
        "proj_removed": "🗑 Project <b>{name}</b> removed from the list. Files were not touched.",
        "proj_delete_confirm": "⚠️ Remove <b>{name}</b> from the list? Files on disk will not be deleted.",
        "proj_no_git": "not a git repository",
        "proj_git_yes": "yes",
        "proj_git_changes": "{count} changed files",
        "proj_add_usage": "Usage: /projects add <name> <path>",
        # ---------------------------------------------------- phase 2: tasks
        "tasks_title": "📋 <b>Tasks</b>\n\n{counts}\n\nFilter: {filter}",
        "tasks_empty": "No tasks in this filter.",
        "tasks_line": "{icon} #{id} · {project} · {status} · {date}",
        "tasks_view": (
            "📋 <b>Task #{id}</b>\n"
            "Project: {project}\n"
            "Status: {status}\n"
            "Attempts: {attempts}/{max}\n"
            "Created: {created}\n\n"
            "<b>Prompt:</b>\n{prompt}\n\n"
            "<b>Result:</b>\n{result}"
        ),
        "tasks_result_empty": "—",
        "tasks_error_line": "\n\n<b>Error:</b>\n{error}",
        "tasks_not_found": "Task not found.",
        "tasks_cancelled": "🛑 Task #{id} cancelled.",
        "tasks_retried": "🔁 Task #{id} queued again.",
        "tasks_cannot_cancel": "This task cannot be cancelled.",
        "tasks_cannot_retry": "This task cannot be retried.",
        "task_status_queued": "Queued",
        "task_status_running": "Running",
        "task_status_completed": "Completed",
        "task_status_failed": "Failed",
        "task_status_cancelled": "Cancelled",
        "tasks_counts": "Queued: {queued} · Running: {running} · Done: {completed} · Failed: {failed}",
        # --------------------------------------------------- phase 2: models
        "models_title": (
            "🧠 <b>Models</b>\n\n"
            "AI provider: <b>{provider}</b>\n"
            "AI model: <code>{model}</code>\n\n"
            "Configured providers: {configured}\n"
            "OpenCode models: {oc_count}"
        ),
        "models_usage": "To set a custom model: /models <provider> <model>",
        "models_provider_saved": "✅ Provider: {provider}",
        "models_unknown": "Unknown provider: {name}",
        "models_no_oc": "OpenCode is not reachable.",
        "models_configured_line": "{count} providers",
        "models_not_configured": "no configured provider",
        # --------------------------------------------------- phase 2: status
        "status_title": (
            "📊 <b>System status</b>\n\n"
            "Version: {version}\n"
            "Uptime: {uptime}\n"
            "Users: {users}\n"
            "Database: {db_size}\n"
            "Tasks: {tasks}\n"
            "AI: {ai}\n"
            "OpenCode: {opencode}\n"
            "Allowed roots: {roots}"
        ),
        "status_public_title": (
            "📊 <b>System status</b>\n\n"
            "Version: {version}\n"
            "Uptime: {uptime}\n"
            "AI: {ai}"
        ),
        "status_ai_ready": "{count} providers configured",
        "status_ai_none": "not configured",
        "status_oc_ready": "reachable · v{version} · {models} models",
        "status_oc_down": "not reachable",
        "status_oc_disabled": "disabled",
        # --------------------------------------------------- phase 2: features
        "feature_ai_enabled": "AI assistant",
        "feature_opencode_enabled": "OpenCode agent",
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
