# راهنمای فارسی راه‌اندازی سرور Tizandish

این ابزار با GitHub Actions، ساختار پایه سرور Discord را ایجاد می‌کند؛ برای اجرای آن به هاست یا سرور دائمی نیاز نیست.

## خروجی
- ۵ دسته و ۱۷ کانال متنی/صوتی
- ۴ نقش: مدیر پروژه، توسعه‌دهنده، آزمایش‌کننده بتا و همکار
- پیام شروع، قوانین، فهرست پروژه‌ها، قالب گزارش خطا و پیام اطلاعیه
- کانال خصوصی تیم و آزمایش بتا با منع دسترسی صریح برای `@everyone`

## مراحل راه‌اندازی

### ۱. ساخت Bot
1. به [Discord Developer Portal](https://discord.com/developers/applications) برو و یک Application جدید بساز.
2. از بخش Bot، ربات را ایجاد و توکن را کپی کن. توکن را فقط در GitHub Secrets ذخیره کن.
3. از بخش OAuth2 → URL Generator این Scopeها را انتخاب کن: `bot` و `applications.commands`.
4. مجوزهای لازم ربات: `Manage Channels`، `Manage Roles`، `View Channels`، `Send Messages`، `Read Message History`، `Embed Links`، `Connect` و `Speak`. مجوز Administrator نده.
5. لینک دعوت را باز کن و ربات را به سرور موردنظر اضافه کن.

### ۲. ثبت Secrets در GitHub
1. در Discord، Developer Mode را فعال کن.
2. روی نام سرور بزن و Copy Server ID را انتخاب کن.
3. در مخزن GitHub به Settings → Secrets and variables → Actions برو و دو Repository Secret بساز:
   - `DISCORD_BOT_TOKEN`: توکن ربات
   - `DISCORD_GUILD_ID`: شناسه عددی سرور

### ۳. اجرای امن
1. به برگه Actions مخزن برو.
2. گردش‌کار **Prepare Tizandish Discord Server** را انتخاب و Run workflow را بزن.
3. بار اول `confirm_apply=false` باشد. این اجرا فقط پیش‌نمایش است.
4. لاگ را بررسی کن؛ نام سرور و موارد CREATE/KEEP باید درست باشند.
5. فقط پس از بررسی، گردش‌کار را دوباره با `confirm_apply=true` اجرا کن.

## نقش‌ها و دسترسی‌ها
نقش‌ها ابتدا بدون مجوز مدیریتی ساخته می‌شوند و به هیچ کاربری خودکار داده نمی‌شوند. نقش مدیر پروژه و توسعه‌دهنده به کانال‌های داخلی دسترسی دارند؛ نقش آزمایش‌کننده بتا فقط به کانال بتا دسترسی دارد. تخصیص نقش‌ها را دستی و فقط برای افراد مورداعتماد انجام بده.

## اصول ایمنی
- هیچ منبع موجودی حذف یا ویرایش نمی‌شود.
- پیام آغازین فقط در کانال جدید همان اجرا ارسال می‌شود.
- کانال‌های خصوصی، در سطح خود کانال نیز دسترسی `@everyone` را رد می‌کنند.
- توکن، کلید API و لینک Webhook را commit نکن.
- برای اجرای مجدد، ابتدا Dry Run را بررسی کن.

## تست و اجرای محلی
Python 3.11 یا جدیدتر:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m py_compile bot/setup_server.py
```

برای اجرای محلی، متغیرهای محیطی `DISCORD_BOT_TOKEN` و `DISCORD_GUILD_ID` را تنظیم کن؛ ابتدا `APPLY_CHANGES=false` و پس از بررسی `APPLY_CHANGES=true`.

## محدودیت فعلی
این برنامه ابزار یک‌باره ساخت اسکلت سرور است، نه ربات دائمی. اعلان خودکار انتشارها، تیکتینگ تعاملی، فرمان‌های Slash و داشبورد مدیریتی می‌توانند در نسخه بعد اضافه شوند.
