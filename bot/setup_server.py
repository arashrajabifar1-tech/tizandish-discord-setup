"""Create a safe, repeatable starter structure for a Tizandish Discord server.

The setup is additive: it creates missing resources only. Existing resources are
never deleted, renamed, or edited, and roles are never assigned automatically.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Iterable

try:
    import discord
except ModuleNotFoundError:  # Structural tests can run without the Discord runtime.
    discord = None  # type: ignore[assignment]


TOKEN = os.getenv("DISCORD_BOT_TOKEN", "").strip()
GUILD_ID_RAW = os.getenv("DISCORD_GUILD_ID", "").strip()
APPLY_CHANGES = os.getenv("APPLY_CHANGES", "false").strip().lower() == "true"

ROLE_SPECS = [
    {"name": "مدیر پروژه", "colour": 0xD4A64A, "hoist": True},
    {"name": "توسعه‌دهنده", "colour": 0x3986D8, "hoist": True},
    {"name": "آزمایش‌کننده بتا", "colour": 0x2EAD78, "hoist": True},
    {"name": "همکار", "colour": 0x8B78C6, "hoist": False},
]

CATEGORY_SPECS = [
    {"name": "📌・شروع و اطلاع‌رسانی", "visibility": "public"},
    {"name": "🚀・پروژه‌ها", "visibility": "public"},
    {"name": "🧪・پشتیبانی", "visibility": "public"},
    {"name": "💬・جامعه", "visibility": "public"},
    {"name": "🔐・تیم داخلی", "visibility": "team"},
]

# category, channel, topic, kind, policy
CHANNEL_SPECS = [
    ("📌・شروع و اطلاع‌رسانی", "welcome", "خوش آمدید؛ از اینجا با جامعه Tizandish آشنا شوید.", "text", "public"),
    ("📌・شروع و اطلاع‌رسانی", "rules", "قوانین و راهنمای مشارکت در سرور.", "text", "readonly"),
    ("📌・شروع و اطلاع‌رسانی", "announcements", "اطلاعیه‌های رسمی و خبرهای مهم مجموعه.", "text", "readonly"),
    ("🚀・پروژه‌ها", "project-catalog", "فهرست پروژه‌ها و لینک نسخه‌های قابل استفاده.", "text", "readonly"),
    ("🚀・پروژه‌ها", "releases", "انتشار نسخه‌های تأییدشده.", "text", "readonly"),
    ("🚀・پروژه‌ها", "build-status", "گزارش ساخت‌ها و تست‌های GitHub Actions.", "text", "public"),
    ("🧪・پشتیبانی", "bug-reports", "گزارش خطا همراه با نام پروژه، نسخه و مراحل بازتولید.", "text", "public"),
    ("🧪・پشتیبانی", "feature-requests", "پیشنهاد قابلیت‌های تازه برای پروژه‌ها.", "text", "public"),
    ("🧪・پشتیبانی", "help-desk", "پرسش و پاسخ و راهنمای نصب.", "text", "public"),
    ("🧪・پشتیبانی", "beta-testing", "بازخورد نسخه‌های آزمایشی؛ فقط برای نقش بتا.", "text", "beta"),
    ("💬・جامعه", "general", "گفت‌وگوی عمومی اعضای جامعه.", "text", "public"),
    ("💬・جامعه", "showcase", "نمایش پروژه‌ها و دستاوردهای اعضا.", "text", "public"),
    ("💬・جامعه", "collaboration", "پیدا کردن همکار، طراح و آزمایش‌کننده.", "text", "public"),
    ("💬・جامعه", "voice-lounge", "گپ صوتی عمومی جامعه.", "voice", "public"),
    ("🔐・تیم داخلی", "team-dev", "بحث فنی و بررسی Pull Requestها.", "text", "team"),
    ("🔐・تیم داخلی", "team-planning", "برنامه‌ریزی انتشارها و کارهای داخلی.", "text", "team"),
    ("🔐・تیم داخلی", "team-voice", "جلسه صوتی خصوصی تیم.", "voice", "team"),
]

SEED_MESSAGES = {
    "welcome": (
        "**به سرور رسمی Tizandish خوش آمدی!** 👋\n"
        "اینجا مرکز معرفی پروژه‌ها، دریافت نسخه‌ها، پشتیبانی و ارتباط با سازندگان است.\n\n"
        "• برای آشنایی با قوانین، #rules را بخوان.\n"
        "• پروژه‌ها و لینک‌های رسمی در #project-catalog هستند.\n"
        "• برای مشکل فنی از #bug-reports استفاده کن و نام پروژه و نسخه را بنویس.\n"
        "• خبر نسخه‌های تأییدشده در #announcements و #releases منتشر می‌شود.\n\n"
        "لطفاً محترمانه گفتگو کن و اطلاعات خصوصی یا کلیدهای دسترسی را ارسال نکن."
    ),
    "rules": (
        "**قوانین سرور Tizandish** 📜\n\n"
        "۱. با همه اعضا محترمانه رفتار کن؛ توهین، آزار و تبعیض ممنوع است.\n"
        "۲. تبلیغات، اسپم و پیام‌های تکراری نفرست.\n"
        "۳. برای گزارش خطا، نام پروژه، نسخه، دستگاه و مراحل بازتولید را بنویس.\n"
        "۴. رمز عبور، توکن، کلید API و لینک خصوصی Webhook را منتشر نکن.\n"
        "۵. فایل‌ها و لینک‌های ناشناس را با احتیاط باز کن.\n"
        "۶. فقط نسخه‌هایی را رسمی بدان که در کانال انتشار و صفحه رسمی پروژه اعلام شده‌اند."
    ),
    "project-catalog": (
        "**فهرست پروژه‌های عمومی Tizandish** 🚀\n\n"
        "• [Hamood Escape](https://github.com/arashrajabifar1-tech/Hamood-scape)\n"
        "• [Green Escape](https://github.com/arashrajabifar1-tech/sefineh_sabz)\n"
        "• [Image Studio](https://github.com/arashrajabifar1-tech/image_cutter)\n"
        "• [Smart Tunnel Pro](https://github.com/arashrajabifar1-tech/SmartTunnelpro)\n"
        "• [XP Paint](https://github.com/arashrajabifar1-tech/Paint-xp)\n\n"
        "وضعیت نسخه‌ها را از صفحه Releases هر مخزن بررسی کن؛ وجود کد یا فایل آزمایشی به معنی انتشار پایدار نیست."
    ),
    "bug-reports": (
        "**قالب پیشنهادی گزارش خطا** 🐛\n"
        "پروژه: \nنسخه برنامه: \nدستگاه و سیستم‌عامل: \n"
        "مرورگر: \nمراحل رخ دادن خطا: \nنتیجه مورد انتظار: \n"
        "نتیجه واقعی: \nتصویر/ویدئو (در صورت نیاز):\n\n"
        "اطلاعات شخصی، توکن و کلیدهای API را از تصویرها حذف کن."
    ),
    "announcements": (
        "**اطلاعیه‌های رسمی Tizandish** 📢\n"
        "خبرهای مهم و تغییرات عمومی در این کانال منتشر می‌شوند؛ "
        "برای جزئیات فنی هر نسخه به #releases مراجعه کن."
    ),
}


def say(message: str) -> None:
    print(message, flush=True)


def find_named(items: Iterable, name: str):
    return next((item for item in items if item.name == name), None)


def bot_overwrite(kind: str):
    return discord.PermissionOverwrite(
        view_channel=True,
        send_messages=True,
        read_message_history=True,
        manage_channels=True,
        connect=(kind == "voice"),
        speak=(kind == "voice"),
    )


async def create_role_if_missing(guild, spec: dict):
    existing = find_named(guild.roles, spec["name"])
    if existing:
        say(f"[KEEP] Role already exists: {spec['name']}")
        return existing

    role = await guild.create_role(
        name=spec["name"],
        colour=discord.Colour(spec["colour"]),
        hoist=spec["hoist"],
        mentionable=False,
        permissions=discord.Permissions.none(),
        reason="Tizandish server structure setup",
    )
    say(f"[CREATED] Role: {role.name}")
    return role


async def create_category_if_missing(guild, spec: dict, role_map: dict):
    existing = find_named(guild.categories, spec["name"])
    if existing:
        say(f"[KEEP] Category already exists (permissions unchanged): {spec['name']}")
        return existing

    overwrites = None
    if spec["visibility"] == "team":
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False)
        }
        for role_name in ("مدیر پروژه", "توسعه‌دهنده"):
            role = role_map.get(role_name)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                    connect=True,
                    speak=True,
                )
        if guild.me is not None:
            overwrites[guild.me] = bot_overwrite("voice")

    category = await guild.create_category(
        name=spec["name"],
        overwrites=overwrites,
        reason="Tizandish server structure setup",
    )
    say(f"[CREATED] Category: {category.name}")
    return category


async def create_channel_if_missing(guild, category, spec: tuple, role_map: dict):
    _, channel_name, topic, kind, policy = spec
    existing = next(
        (
            channel for channel in guild.channels
            if channel.name == channel_name and channel.category_id == category.id
        ),
        None,
    )
    if existing:
        say(f"[KEEP] Channel already exists (settings unchanged): {category.name}/{channel_name}")
        return existing, False

    overwrites = None
    if policy == "readonly":
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=False,
                create_public_threads=False,
                create_private_threads=False,
                send_messages_in_threads=False,
            )
        }
        for role_name in ("مدیر پروژه", "توسعه‌دهنده"):
            role = role_map.get(role_name)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                )
        if guild.me is not None:
            overwrites[guild.me] = bot_overwrite(kind)

    elif policy in {"beta", "team"}:
        # Channel-level deny protects private channels even inside an existing
        # category whose @everyone permissions might be public.
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False)
        }
        allowed_roles = (
            ("مدیر پروژه", "توسعه‌دهنده", "آزمایش‌کننده بتا")
            if policy == "beta"
            else ("مدیر پروژه", "توسعه‌دهنده")
        )
        for role_name in allowed_roles:
            role = role_map.get(role_name)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=(kind == "text"),
                    read_message_history=True,
                    connect=(kind == "voice"),
                    speak=(kind == "voice"),
                )
        if guild.me is not None:
            overwrites[guild.me] = bot_overwrite(kind)

    common = {
        "name": channel_name,
        "category": category,
        "overwrites": overwrites,
        "reason": "Tizandish server structure setup",
    }
    if kind == "voice":
        channel = await guild.create_voice_channel(**common)
    else:
        channel = await guild.create_text_channel(
            **common,
            topic=topic,
            slowmode_delay=3 if channel_name in {"bug-reports", "feature-requests"} else 0,
        )
    say(f"[CREATED] {kind.title()} channel: {category.name}/{channel.name}")
    return channel, True


async def seed_new_channel(channel, created: bool) -> None:
    if not created or not isinstance(channel, discord.TextChannel):
        return
    message = SEED_MESSAGES.get(channel.name)
    if message:
        await channel.send(message, allowed_mentions=discord.AllowedMentions.none())
        say(f"[SEEDED] Starter message: #{channel.name}")


async def preview(guild) -> None:
    say("DRY RUN — no changes will be made.")
    for spec in ROLE_SPECS:
        mark = "KEEP" if find_named(guild.roles, spec["name"]) else "CREATE"
        say(f"[{mark}] Role: {spec['name']}")
    for spec in CATEGORY_SPECS:
        mark = "KEEP" if find_named(guild.categories, spec["name"]) else "CREATE"
        say(f"[{mark}] Category: {spec['name']}")
    for category_name, channel_name, _topic, kind, _policy in CHANNEL_SPECS:
        category = find_named(guild.categories, category_name)
        exists = bool(
            category and any(
                channel.name == channel_name and channel.category_id == category.id
                for channel in guild.channels
            )
        )
        mark = "KEEP" if exists else "CREATE"
        say(f"[{mark}] {kind.title()} channel: {category_name}/{channel_name}")
    say("Set APPLY_CHANGES=true and run the workflow again to apply this plan.")


async def main() -> None:
    if discord is None:
        raise RuntimeError(
            "Missing dependency: install discord.py using requirements.txt."
        )
    if not TOKEN:
        raise RuntimeError("Missing GitHub secret: DISCORD_BOT_TOKEN")
    if not GUILD_ID_RAW.isdigit():
        raise RuntimeError("DISCORD_GUILD_ID must be the numeric Server ID")

    guild_id = int(GUILD_ID_RAW)
    intents = discord.Intents.none()
    intents.guilds = True
    client = discord.Client(intents=intents)
    finished = asyncio.Event()
    failure: Exception | None = None

    @client.event
    async def on_ready() -> None:
        nonlocal failure
        if finished.is_set():
            return
        try:
            guild = client.get_guild(guild_id)
            if guild is None:
                raise RuntimeError(
                    "Bot cannot see this server. Check DISCORD_GUILD_ID and the bot invite."
                )

            say(f"Connected as {client.user}; target server: {guild.name} ({guild.id})")
            if not APPLY_CHANGES:
                await preview(guild)
                return

            me = guild.me
            if (
                me is None
                or not me.guild_permissions.manage_channels
                or not me.guild_permissions.manage_roles
            ):
                raise RuntimeError(
                    "The bot needs Manage Channels and Manage Roles. Do not grant Administrator."
                )

            role_map = {}
            for role_spec in ROLE_SPECS:
                role_map[role_spec["name"]] = await create_role_if_missing(
                    guild, role_spec
                )

            category_map = {}
            for category_spec in CATEGORY_SPECS:
                category_map[category_spec["name"]] = await create_category_if_missing(
                    guild, category_spec, role_map
                )

            for channel_spec in CHANNEL_SPECS:
                category = category_map[channel_spec[0]]
                channel, created = await create_channel_if_missing(
                    guild, category, channel_spec, role_map
                )
                await seed_new_channel(channel, created)

            say("SUCCESS: setup completed; existing server resources were left untouched.")
            say("Next: assign the new roles manually to trusted members in Discord.")

        except Exception as exc:
            failure = exc
            say(f"ERROR: {type(exc).__name__}: {exc}")
        finally:
            finished.set()
            await client.close()

    await client.start(TOKEN)
    if failure is not None:
        raise RuntimeError("Discord server setup failed; see the error above.") from failure


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:  # noqa: BLE001 - concise CI failure message
        say(f"ERROR: {exc}")
        sys.exit(1)
