"""Standalone script to register Telegram bot commands and activate the Menu button."""

import asyncio
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from telegram import Bot
import config
from bot import BOT_COMMANDS, setup_bot_commands


async def main() -> None:
    """Register commands and configure the Telegram Menu button."""
    if not config.TELEGRAM_BOT_TOKEN:
        print("❌ Error: TELEGRAM_BOT_TOKEN is not defined in .env!")
        sys.exit(1)

    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
    me = await bot.get_me()
    print("=" * 65)
    print(f"🤖 Bot: @{me.username} ({me.first_name})")
    print("⚙️  Configuring Telegram Bot Menu button & commands...")

    await setup_bot_commands(bot)

    # Verify configuration
    commands = await bot.get_my_commands()
    menu_button = await bot.get_chat_menu_button()

    print("\n✅ Successfully updated Telegram Bot commands:")
    for cmd in commands:
        print(f"  /{cmd.command:<12} - {cmd.description}")

    print(f"\n🔘 Chat Menu Button: {menu_button.type}")
    print("🎉 Blue 'Menu' button is now ACTIVE on Telegram!")
    print("=" * 65)


if __name__ == "__main__":
    asyncio.run(main())
