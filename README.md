# Telegram AI Developer Platform

بوت تيليغرام احترافي مكتوب بلغة **Python 3**، مبني على **python-telegram-bot 22** و **asyncio** و **SQLite**، ويعمل على هاتف Android عبر **Termux**. المشروع مُنظّم ليكون قاعدة قابلة للتطوير المستمر بواسطة OpenCode دون كسر الميزات الموجودة.

---

## 1. الميزات الحالية

| الميزة | التفاصيل |
|---|---|
| `/start` | رسالة ترحيب + قائمة رئيسية تفاعلية |
| `/help` | شرح الأوامر والوسائط |
| `/settings` | تغيير اللغة (عربي/إنجليزي) وتفعيل/تعطيل الإشعارات |
| `/myid` | عرض Telegram User ID الخاص بالمستخدم |
| `/admin` | لوحة إدارة كاملة لمالك البوت فقط |
| تسجيل المستخدمين | تلقائي عند أول تفاعل، في جدول `users` |
| الرد على الرسائل النصية | رد فوري يؤكد الاستلام (نموذج قابل للتوسعة) |
| الصور والملفات | استلام صورة/ملف، عرض البيانات، وإعادة إرساله عبر `file_id` |
| اللغة | نصوص كاملة بالعربية والإنجليزية + حفظ لغة كل مستخدم |
| الإدارة | إحصائيات، مستخدمون، حظر/إلغاء حظر، حذف، إشعار جماعي، خصائص، أخطاء، سجل، نسخ احتياطي |
| الأمان | توكن في `.env` فقط، تحقق من المدير، منع أوامر Shell، نسخ احتياطي قبل الحذف والترقيات |
| الاستقرار | معالجة أخطاء مركزية، إعادة اتصال تلقائية، إعادة تشغيل عند الانهيار، سجلات دوّارة |
| اختبارات | 46 اختبارًا آليًا (pytest) تغطي القاعدة والخدمات والترجمات ولوحات المفاتيح والصلاحيات والمعالجات |

---

## 2. بنية المشروع

```text
telegram_ai_bot/
├── bot/
│   ├── __init__.py
│   ├── app.py                  # مصنع التطبيق وربط المعالجات
│   ├── config.py               # قراءة .env والتحقق من الإعدادات
│   ├── admin/
│   │   ├── __init__.py
│   │   └── panel.py            # تنفيذ لوحة الإدارة
│   ├── handlers/
│   │   ├── admin.py            # إعادة تصدير معالجات الإدارة
│   │   ├── errors.py           # معالج الأخطاء المركزي
│   │   ├── media.py            # الصور والملفات
│   │   ├── menu.py             # أزرار القائمة الرئيسية
│   │   ├── settings.py         # اللغة والإشعارات
│   │   ├── start.py            # /start /help /myid
│   │   ├── text.py             # الرسائل النصية + إدخال الإشعار
│   │   └── track.py            # تسجيل المستخدم/الحظر/الصيانة (group -1)
│   ├── keyboards/
│   │   ├── callbacks.py        # ثوابت callback_data
│   │   └── inline.py           # كل لوحات الأزرار
│   ├── database/
│   │   ├── connection.py       # SQLite غير متزامن + نسخ احتياطي
│   │   ├── schema.py           # ترقيات مخطط القاعدة
│   │   ├── users.py
│   │   ├── events.py
│   │   ├── features.py
│   │   └── broadcasts.py
│   ├── services/
│   │   ├── i18n.py             # نصوص ar/en
│   │   ├── stats.py
│   │   ├── broadcast.py
│   │   ├── backup.py
│   │   └── logs.py
│   └── utils/
│       ├── decorators.py       # admin_only
│       ├── formatting.py
│       ├── logger.py
│       └── telegram_ui.py
├── tests/                      # 46 اختبارًا
├── data/                       # bot.db (غير مرفوع إلى Git)
├── logs/                       # bot.log + stdout.log
├── backups/                    # نسخ SQLite
├── main.py                     # نقطة التشغيل
├── install.sh
├── start.sh
├── stop.sh
├── status.sh
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .env                        # الأسرار (مستثنى من Git)
├── .env.example
├── .gitignore
├── AGENTS.md                   # قواعد التطوير عبر OpenCode
└── README.md
```

---

## 3. التثبيت على Termux

```bash
pkg update && pkg install python git
cd /root/projects/telegram_ai_bot
./install.sh
```

`install.sh` يقوم تلقائيًا بـ:

1. إنشاء بيئة افتراضية `.venv`.
2. تثبيت المتطلبات من `requirements.txt`.
3. إنشاء مجلدات `data/` و`logs/` و`backups/`.
4. إنشاء `.env` من `.env.example` إن لم يكن موجودًا (بصلاحيات `600`).
5. تهيئة قاعدة البيانات وخصائص البوت.

> إن لم يكن المشروع في هذا المسار، انتقل إلى مجلد المشروع أولًا ثم نفّذ `./install.sh`.

---

## 4. إدخال التوكن بطريقة آمنة

**التوكن لا يُكتب داخل أي ملف Python.** مكانه الوحيد هو `.env`.

1. افتح محادثة [@BotFather](https://t.me/BotFather) في تيليغرام.
2. أنشئ بوتًا: `/newbot`، أو استرجع توكن بوت موجود: `/mybots` → اختر البوت → **API Token**.
3. عدّل `.env`:

```bash
nano .env
```

```dotenv
TELEGRAM_BOT_TOKEN=123456789:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_IDS=123456789
```

4. احمِ الملف:

```bash
chmod 600 .env
```

5. تحقق من الاتصال:

```bash
.venv/bin/python main.py --check
```

يجب أن تظهر رسالة مثل:

```text
OK: connected as @your_bot (id=...)
```

> **ملاحظة أمنية مهمة:** التوكن الحالي موجود في `.env` فقط، و`.env` مستثنى من Git. إذا شاركت التوكن في محادثة أو مستودع علني، أبطله فورًا من BotFather عبر `/revoke` ثم ضع التوكن الجديد في `.env`.

### إعداد مالك البوت (Admin)

1. شغّل البوت: `./start.sh`.
2. أرسل `/myid` للبوت من حسابك الشخصي.
3. انسخ الرقم وضعه في `.env`:

```dotenv
ADMIN_IDS=123456789
```

4. أعد التشغيل:

```bash
./stop.sh && ./start.sh
```

5. أرسل `/admin` — ستظهر لوحة الإدارة.

يمكن وضع أكثر من مدير: `ADMIN_IDS=111111111,222222222`.

> بدون `ADMIN_IDS` يعمل البوت بشكل طبيعي لكن لوحة الإدارة تكون معطّلة، ويظهر تحذير في السجلات. لا يوجد أي مسار يسمح للمستخدمين بترقية أنفسهم إلى مدير.

---

## 5. التشغيل والإيقاف

```bash
./start.sh     # تشغيل في الخلفية (nohup) مع PID في logs/bot.pid
./status.sh    # هل يعمل؟ + آخر السجلات
./stop.sh      # إيقاف آمن (SIGTERM ثم SIGKILL عند الحاجة)
```

متابعة السجلات:

```bash
tail -f logs/bot.log
tail -f logs/stdout.log
```

- `logs/bot.log`: سجل دوّار (2MB × 5 ملفات).
- `logs/stdout.log`: مخرجات العملية عند التشغيل عبر `start.sh`.

### إعادة الاتصال والاستقرار

- PTB يعيد الاتصال تلقائيًا عند انقطاع الشبكة.
- `main.py` يعيد بناء التطبيق وإعادة التشغيل تلقائيًا عند أي انهيار، مع تأخير تصاعدي حتى 5 دقائق.
- عند وجود نسخة أخرى تعمل بنفس التوكن يظهر خطأ `Conflict` واضح في السجل وينتظر 20 ثانية.

### ملاحظات Termux

- نفّذ `termux-wake-lock` لمنع Android من إيقاف Termux أثناء العمل.
- عطّل تحسين البطارية لتطبيق Termux من إعدادات Android.
- لبدء البوت تلقائيًا بعد إعادة التشغيل، ثبّت **Termux:Boot** وضع `start.sh` في `~/.termux/boot/`.
- لا تشغّل أكثر من نسخة واحدة من البوت بنفس التوكن.

---

## 6. طريقة الاختبار

### اختبارات آلية

```bash
.venv/bin/python -m pytest
```

النتيجة الحالية: **46 passed**.

تغطي الاختبارات: التهيئة، القاعدة والترقيات، المستخدمين، الحظر، الخصائص، الأحداث، النسخ الاحتياطي والاحتفاظ، الإحصائيات، الإرسال الجماعي، الترجمات (تطابق المفاتيح)، لوحات المفاتيح (طول callback_data)، وعزل صلاحيات المدير.

### فحص الاتصال والتهيئة

```bash
.venv/bin/python main.py --check
.venv/bin/python main.py --init-db
```

### اختبار يدوي في تيليغرام

1. `/start` → تظهر القائمة الرئيسية.
2. اضغط **الدردشة** ثم أرسل نصًا → يرد البوت بنصك.
3. أرسل صورة أو ملفًا → يعرض الحجم، واضغط **أعد إرساله إليّ**.
4. **الإعدادات** → غيّر اللغة إلى English → تتغير النصوص.
5. `/myid` → يظهر معرّفك.
6. بعد إضافة `ADMIN_IDS` وإعادة التشغيل: `/admin` → جرّب الإحصائيات، المستخدمين، الخصائص، نسخة احتياطية.
7. غيّر خاصية **وضع الصيانة** ثم جرّب من حساب آخر (يجب أن يُمنع غير المدير).

---

## 7. الأوامر

| الأمر | الوصف |
|---|---|
| `/start` | الترحيب والقائمة الرئيسية |
| `/help` | المساعدة |
| `/settings` | اللغة والإشعارات |
| `/myid` | عرض Telegram User ID |
| `/admin` | لوحة الإدارة (المدير فقط) |

الأزرار الرئيسية: الدردشة، المساعدة، الإعدادات، حول البوت، ملف تجريبي، معرّفي، الإدارة (للمدير).

---

## 8. لوحة الإدارة

| القسم | ما يفعله |
|---|---|
| 📊 الإحصائيات | إجمالي المستخدمين، الجدد اليوم، النشطون اليوم، المحظورون، الرسائل، الأخطاء، التحذيرات، حجم القاعدة، مدة التشغيل، حالة الخصائص |
| 👥 المستخدمون | قائمة بصفحات، بحث بالبيانات الأساسية، تفاصيل مستخدم |
| 🚫 حظر / إلغاء حظر | يمنع المستخدم من كل تفاعل فورًا |
| 🗑 حذف | حذف نهائي بعد تأكيد + **نسخة احتياطية إلزامية قبل الحذف** |
| 📢 إشعار جماعي | كتابة النص → معاينة → إرسال خلفي إلى المستخدمين المفعّلين للإشعارات، مع تقرير نجاح/فشل |
| ⚙️ الخصائص | تشغيل/إيقاف: الدردشة النصية، الصور والملفات، الإشعارات الجماعية، وضع الصيانة |
| ❌ الأخطاء | آخر 10 أحداث `ERROR`/`WARNING` مع التوقيت والمستخدم |
| 📜 السجل | آخر 40 سطرًا من `logs/bot.log` |
| 💾 نسخة احتياطية | إنشاء نسخة SQLite فورية واقتصاص النسخ القديمة |
| 📢 سجل الإشعارات | آخر 5 عمليات إرسال مع النتائج |

حسابات المديرين محمية من الحظر والحذف. كل محاولة وصول غير مصرّح بها تُسجّل كحدث أمني `WARNING`.

### النسخ الاحتياطي

- كل نسخة تُنشأ عبر `sqlite3.Connection.backup` (آمنة أثناء العمل).
- تُحفظ في `backups/` بصيغة `label_YYYYmmdd-HHMMSS.db`.
- يتم الاحتفاظ بآخر `BACKUP_KEEP` نسخة (افتراضيًا 10).
- تُنشأ نسخة تلقائيًا:
  - قبل أي ترقية لمخطط قاعدة البيانات.
  - قبل حذف أي مستخدم من لوحة الإدارة.

لاستعادة نسخة:

```bash
./stop.sh
cp backups/your_backup.db data/bot.db
rm -f data/bot.db-wal data/bot.db-shm
./start.sh
```

---

## 9. قاعدة البيانات

| الجدول | المحتوى |
|---|---|
| `users` | المستخدمون، اللغة، الحظر، الإشعارات، عدد الرسائل، آخر نشاط |
| `events` | سجل الأحداث والأخطاء والأحداث الأمنية |
| `feature_flags` | خصائص التشغيل/الإيقاف |
| `broadcasts` | سجل الإشعارات الجماعية ونتائجها |

- الترقيات مُرقّمة في `bot/database/schema.py` وتُطبّق عبر `PRAGMA user_version`.
- **لا تعدّل ترقية قديمة**؛ أضف ترقية جديدة في نهاية القائمة.
- يتم تفعيل WAL و`busy_timeout` و`foreign_keys` تلقائيًا.

### استمرارية الأزرار في السحابة

`data/bot.db` مستثنى من Git، لذلك لا ينتقل بين تشغيلات السحابة (GitHub Actions / Render).
الملف الوحيد الذي يحمل الحالة هو `data/buttons.json`:

- عند الإقلاع: إذا كانت قاعدة البيانات فارغة يُستورد `data/buttons.json` تلقائيًا.
- أثناء التشغيل: يُصدَّر الملف كل 30 ثانية (مهمة `_sync_buttons_loop` في `bot/app.py`)، وعند الإيقاف الآمن.
- في GitHub Actions: يدفع `bot-worker.yml` الملف إلى Git كل دقيقتين عند تغيّره، لأن المهمة تُقتل بعد 6 ساعات.
- على Render (الخطة المجانية): لا يوجد قرص دائم، فأي تعديل على الأزرار يضيع عند إعادة النشر. الحل هو تشغيل العامل على GitHub Actions فقط، أو إضافة قرص دائم على خطة مدفوعة.

---

## 10. الأمان

- التوكن في `.env` فقط، و`.env` ضمن `.gitignore` وبصلاحيات `600`.
- لا أوامر Shell من المستخدمين، ولا تنفيذ ديناميكي لأي إدخال.
- كل أوامر الإدارة محمية بـ `@admin_only` عبر `ADMIN_IDS`.
- منع المدير من حظر/حذف حساب مدير آخر.
- جميع النصوص الديناميكية في HTML يتم `escape` لها لمنع كسر الرسائل.
- النسخ الاحتياطي قبل العمليات الخطيرة.
- الأخطاء تُسجّل محليًا وتُرسل للمديرين عند تفعيل `NOTIFY_ERRORS`.
- التوكن لا يُسجّل في ملفات السجل ولا يُطبع في رسائل الخطأ.

---

## 11. متغيرات البيئة

| المتغير | الافتراضي | الوصف |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | **إلزامي** توكن BotFather |
| `ADMIN_IDS` | فارغ | معرّفات المديرين مفصولة بفاصلة |
| `DEFAULT_LANGUAGE` | `ar` | لغة المستخدمين الجدد (`ar`/`en`) |
| `LOG_LEVEL` | `INFO` | مستوى السجل |
| `TIMEZONE` | `Asia/Riyadh` | توقيت إحصائية «اليوم» |
| `BROADCAST_DELAY` | `0.05` | تأخير بين رسائل الإشعار |
| `BACKUP_KEEP` | `10` | عدد النسخ المحتفظ بها |
| `NOTIFY_ERRORS` | `true` | إرسال الأخطاء للمديرين |
| `DATA_DIR` / `DB_PATH` / `LOGS_DIR` / `BACKUPS_DIR` | مسارات المشروع | تخصيص اختياري للمسارات |

---

## 12. التطوير عبر OpenCode

افتح المشروع في OpenCode:

```bash
cd /root/projects/telegram_ai_bot
opencode
```

اقرأ `AGENTS.md` أولًا؛ يحتوي قواعد إلزامية. دورة العمل الموصى بها:

```bash
# 1. فحص الحالة
git status
.venv/bin/python -m pytest

# 2. إجراء التعديل

# 3. الاختبار
.venv/bin/python -m pytest
.venv/bin/python main.py --check

# 4. إعادة التشغيل فقط بعد النجاح
./stop.sh && ./start.sh && ./status.sh
```

### وصفة: إضافة أمر جديد

1. أضف الدالة في `bot/handlers/` (مثال: `bot/handlers/start.py`).
2. سجّل `CommandHandler` في `bot/app.py`.
3. أضف النصوص إلى `bot/services/i18n.py` في **القاموسين** `ar` و`en`.
4. أضف الاختبار في `tests/`.
5. وثّق الأمر في هذا الملف (README).

### وصفة: إضافة زر أو شاشة

1. أضف ثابت `callback_data` في `bot/keyboards/callbacks.py` (أقل من 64 بايت).
2. أضف الدالة في `bot/keyboards/inline.py`.
3. أضف المعالج في `bot/handlers/` وسجّله في `bot/app.py`.
4. أضف مفاتيح الترجمة والاختبارات.

### وصفة: إضافة خاصية قابلة للإيقاف

1. أضف المفتاح والوصف الافتراضي في `DEFAULT_FEATURES` داخل `bot/database/features.py`.
2. تحقق منها في المعالج عبر `await features.is_enabled("key")`.
3. أضف الترجمة `feature_<key>` في اللغتين. تظهر تلقائيًا في لوحة الخصائص.

### وصفة: تعديل قاعدة البيانات

1. أضف SQL جديدًا في نهاية `MIGRATIONS` في `bot/database/schema.py`.
2. شغّل `main.py --check` لتطبيق الترقية (تأخذ نسخة احتياطية تلقائيًا).
3. حدّث المستودع المقابل واختباراته.

### وصفة: Broadcast وسائط

حاليًا الإشعار نصي فقط. لتوسيعه: خزّن `file_id` في `broadcasts` عبر ترقية جديدة، ثم استخدم `send_photo`/`send_document` في `bot/services/broadcast.py` مع نفس آلية `RetryAfter`.

---

## 13. استكشاف الأخطاء

| المشكلة | الحل |
|---|---|
| `Configuration error: TELEGRAM_BOT_TOKEN is missing` | أضف التوكن في `.env` |
| `Invalid token` | التوكن خاطئ/ملغى؛ أنشئ واحدًا جديدًا من BotFather |
| `Another process is already polling` | نسخة أخرى تعمل؛ `./stop.sh` ثم تأكد من عدم وجود عملية قديمة |
| لوحة الإدارة لا تظهر | أضف معرّفك في `ADMIN_IDS` وأعد التشغيل |
| البوت يتوقف عند إغلاق Termux | فعّل `termux-wake-lock` وعطّل تحسين البطارية |
| أزرار لا تستجيب | راجع `logs/bot.log`؛ غالبًا خطأ في معالج أو قاعدة البيانات |
| تعارض/خطأ في قاعدة البيانات | `./stop.sh` ثم استعد نسخة من `backups/` |
| لا تصل رسائل الإشعار | المستخدم أوقف الإشعارات أو حظر البوت؛ راجع تقرير النجاح/الفشل |

---

## 14. الترخيص

هذا المشروع مخصص للاستخدام الشخصي والتطوير الحر. أضف رخصة من اختيارك قبل النشر العام إن رغبت.

---

## 15. Automatic GitHub Release Publisher

The separate **NB Auto Publisher** workflow checks all public, non-fork, non-archived repositories owned by `nadjmbo-pixel` every 30 minutes and posts new GitHub Releases to [@nbmodss](https://t.me/nbmodss).

- Adds a direct **Download APK** button when the release includes an `.apk` asset.
- Otherwise links to the GitHub release page.
- Includes concise release notes and links to the source repository.
- Tracks release IDs and tags to avoid duplicate announcements.
- The first run initializes existing releases without flooding the channel with old posts.

### One-time setup

1. Create a Telegram bot with [@BotFather](https://t.me/BotFather).
2. Add it to `@nbmodss` as an administrator with **Post Messages** permission.
3. In this repository, open **Settings → Secrets and variables → Actions** and create a repository secret named `TELEGRAM_BOT_TOKEN`.
4. Paste the bot token into that secret only. Never commit or share it.
5. Open **Actions → Telegram Release Publisher → Run workflow**. The first run initializes the release history.
6. New releases are then announced automatically, usually within 30 minutes.

GitHub provides `GITHUB_TOKEN` automatically; no manual secret is needed for it. Setup and troubleshooting details: [docs/TELEGRAM_AUTO_PUBLISHER.md](docs/TELEGRAM_AUTO_PUBLISHER.md).
