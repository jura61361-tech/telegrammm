"""Local entrypoint runner for NSAF Telegram Bot (Long-polling mode)."""

import sys
import logging

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import config
from bot import build_application
from knowledge_base import kb

logger = logging.getLogger("nsaf_bot.runner")


def main() -> None:
    """Initialize and run the Telegram bot in long-polling mode."""
    config.validate_config(require_telegram=True)

    if not config.TELEGRAM_BOT_TOKEN:
        print("=" * 65)
        print("❌ កំហុស៖ មិនទាន់មាន TELEGRAM_BOT_TOKEN នៅក្នុងឯកសារ .env នៅឡើយទេ!")
        print("Error: TELEGRAM_BOT_TOKEN is not defined in .env.")
        print("=" * 65)
        sys.exit(1)

    print("=" * 65)
    print("🇰🇭 មូលនិធិជាតិជំនួយសង្គម (ម.ជ.ជ. / NSAF) - Telegram AI Assistant")
    print(f"🔹 Gemini Model: {config.MODEL_NAME}")
    print(f"🔹 Knowledge Items Loaded: {len(kb.get_all())} items in {len(kb.get_categories())} categories")
    print("🔹 Running in Local Long-Polling Mode...")
    print("👉 Press Ctrl+C to stop the bot.")
    print("=" * 65)

    try:
        app = build_application()
        app.run_polling(drop_pending_updates=False)
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user. Goodbye!")
    except Exception as exc:
        logger.exception(f"Fatal error starting bot: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
