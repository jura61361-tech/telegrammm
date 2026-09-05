"""CLI utility to manage Telegram Bot Webhook for Vercel deployment."""

import argparse
import asyncio
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from telegram import Bot
import config
from bot import setup_bot_commands


async def show_webhook_info(bot: Bot) -> None:
    """Print current Telegram webhook status."""
    info = await bot.get_webhook_info()
    print("=" * 60)
    print("📡 Current Telegram Webhook Status:")
    print(f"  URL: {info.url if info.url else '(None - Polling Mode Ready)'}")
    print(f"  Has Custom Certificate: {info.has_custom_certificate}")
    print(f"  Pending Update Count: {info.pending_update_count}")
    if info.last_error_date:
        print(f"  Last Error Date: {info.last_error_date}")
        print(f"  Last Error Message: {info.last_error_message}")
    if info.max_connections:
        print(f"  Max Connections: {info.max_connections}")
    print("=" * 60)


async def set_webhook_url(bot: Bot, url: str, secret: str = "") -> None:
    """Set the Telegram webhook URL and configure bot commands."""
    clean_url = url.rstrip("/")
    # If the user only gave domain (e.g. https://nsaf-bot.vercel.app), use the root or /api/index
    if not clean_url.startswith("https://"):
        print("❌ Error: Telegram Webhook URL must use HTTPS protocol (e.g. https://your-app.vercel.app)")
        sys.exit(1)

    print(f"Setting webhook to: {clean_url} ...")
    secret_token = secret or config.WEBHOOK_SECRET or None
    success = await bot.set_webhook(
        url=clean_url,
        secret_token=secret_token,
        drop_pending_updates=True,
    )
    if success:
        print(f"✅ Successfully set Telegram Webhook to: {clean_url}")
        if secret_token:
            print("🔒 Webhook secret token configured.")
        print("⚙️  Configuring bot commands and Menu button...")
        await setup_bot_commands(bot)
        print("✅ Bot commands and Menu button configured successfully.")
    else:
        print("❌ Failed to set webhook.")


async def delete_webhook_url(bot: Bot) -> None:
    """Delete current webhook so local polling mode can be used."""
    print("Deleting webhook from Telegram...")
    success = await bot.delete_webhook(drop_pending_updates=True)
    if success:
        print("✅ Successfully deleted webhook! You can now run the bot locally via polling (`python run.py`).")
    else:
        print("❌ Failed to delete webhook.")


def main() -> None:
    """Parse arguments and manage webhook."""
    parser = argparse.ArgumentParser(
        description="Manage Telegram Bot Webhook and Menu for Vercel Deployment."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--set",
        metavar="URL",
        help="Set the Telegram webhook URL (e.g., https://your-app.vercel.app)",
    )
    group.add_argument(
        "--delete",
        action="store_true",
        help="Delete the active webhook to allow local polling",
    )
    group.add_argument(
        "--info",
        action="store_true",
        help="Display current webhook information from Telegram",
    )
    group.add_argument(
        "--menu",
        action="store_true",
        help="Configure Telegram Bot Menu button and official commands",
    )
    parser.add_argument(
        "--secret",
        default="",
        help="Optional secret token for verifying webhook requests",
    )

    args = parser.parse_args()

    if not config.TELEGRAM_BOT_TOKEN:
        print("❌ Error: TELEGRAM_BOT_TOKEN not found in .env!")
        sys.exit(1)

    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)

    async def run() -> None:
        async with bot:
            if args.info:
                await show_webhook_info(bot)
            elif args.set:
                await set_webhook_url(bot, args.set, args.secret)
            elif args.delete:
                await delete_webhook_url(bot)
            elif args.menu:
                print("Configuring bot commands and Telegram Menu button...")
                await setup_bot_commands(bot)
                print("✅ Telegram Menu button and commands configured successfully!")

    asyncio.run(run())


if __name__ == "__main__":
    main()
