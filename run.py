"""Local entrypoint runner for NSAF Telegram Bot (Long-polling mode)."""

import sys
import logging

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from src import config
from src.bot import build_application

logger = logging.getLogger("nsaf_bot.runner")


def main() -> None:
    """Initialize and run the Telegram bot using long-polling."""
    config.validate_config(require_telegram=True)

    if not config.TELEGRAM_BOT_TOKEN:
        print("=" * 65)
        print("❌ កំហុស៖ មិនទាន់មាន TELEGRAM_BOT_TOKEN នៅឡើយទេ!")
        print("Error: TELEGRAM_BOT_TOKEN is not defined.")
        print("សូមបង្កើតឯកសារ .env ដោយចម្លងពី .env.example ហើយបញ្ចូល Bot Token របស់អ្នក។")
        print("Please copy .env.example to .env and set your TELEGRAM_BOT_TOKEN.")
        print("=" * 65)
        sys.exit(1)

    print("=" * 65)
    print("🇰🇭 NSAF AI Information Assistant Telegram Bot (ម.ជ.ជ.)")
    print(f"🔹 Gemini Model: {config.MODEL_NAME}")
    print(f"🔹 Global Gemini Key: {'Configured ✅' if config.GEMINI_API_KEY else 'Not set (per-user /setkey mode) ⚠️'}")
    print("🔹 Running in Local Long-Polling Mode...")
    print("👉 Press Ctrl+C to stop the bot.")
    print("=" * 65)

    try:
        app = build_application()
        app.run_polling(drop_pending_updates=True)
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user. Goodbye!")
    except Exception as exc:
        logger.exception(f"Fatal error starting bot: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
