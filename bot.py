"""Main application builder and entry point for NSAF Telegram Bot."""

import logging
from telegram import Bot, BotCommand, MenuButtonCommands
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

import config
from telegram_handlers import (
    about_command,
    button_callback_handler,
    contact_command,
    documents_command,
    error_handler,
    faq_command,
    handle_text_message,
    help_command,
    menu_command,
    news_command,
    programs_command,
    reset_command,
    start_command,
)

logger = logging.getLogger("nsaf_bot")

BOT_COMMANDS = [
    BotCommand("menu", "📋 មឺនុយចម្បង (Main Menu)"),
    BotCommand("programs", "👨‍👩‍👧‍👦 កម្មវិធីជំនួយសង្គម (Programs)"),
    BotCommand("faq", "❓ សំណួរញឹកញាប់ (FAQ)"),
    BotCommand("contact", "📞 ទំនាក់ទំនង & Hotline (Contact)"),
    BotCommand("news", "📢 ព័ត៌មាន & សេចក្តីជូនដំណឹង (News)"),
    BotCommand("documents", "📚 ឯកសារបទដ្ឋានគតិយុត្ត (Documents)"),
    BotCommand("about", "🏛️ អំពី ម.ជ.ជ. (About NSAF)"),
    BotCommand("reset", "🔄 សម្អាតការសន្ទនា (Reset Chat)"),
    BotCommand("help", "ℹ️ របៀបប្រើប្រាស់ (User Guide)"),
    BotCommand("start", "🚀 ចាប់ផ្តើម (Start Bot)"),
]


async def setup_bot_commands(bot: Bot) -> None:
    """Register official commands and configure the Telegram Menu button."""
    try:
        await bot.set_my_commands(BOT_COMMANDS)
        await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
        logger.info("Successfully registered bot commands and configured Menu button.")
    except Exception as exc:
        logger.warning(f"Failed to register bot commands on Telegram: {exc}")


def build_application(token: str = "") -> Application:
    """Construct and configure the Telegram Application instance with all handlers."""
    bot_token = token or config.TELEGRAM_BOT_TOKEN
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN must be provided to build application.")

    async def _post_init(application: Application) -> None:
        """Hook called by run_polling to set up commands and menu button."""
        await setup_bot_commands(application.bot)

    app = ApplicationBuilder().token(bot_token).post_init(_post_init).build()

    # 1. Command Handlers
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("programs", programs_command))
    app.add_handler(CommandHandler("faq", faq_command))
    app.add_handler(CommandHandler("contact", contact_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CommandHandler("news", news_command))
    app.add_handler(CommandHandler("documents", documents_command))
    app.add_handler(CommandHandler("reset", reset_command))

    # 2. Inline Keyboard Callback Handler
    app.add_handler(CallbackQueryHandler(button_callback_handler))

    # 3. Message Handler for Natural Language Text Questions
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))

    # 4. Global Error Handler
    app.add_error_handler(error_handler)

    return app

