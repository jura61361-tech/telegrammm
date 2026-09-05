"""Main application builder and entry point for NSAF Telegram Bot."""

import logging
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
    news_command,
    programs_command,
    reset_command,
    start_command,
)

logger = logging.getLogger("nsaf_bot")


def build_application(token: str = "") -> Application:
    """Construct and configure the Telegram Application instance with all handlers."""
    bot_token = token or config.TELEGRAM_BOT_TOKEN
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN must be provided to build application.")

    app = ApplicationBuilder().token(bot_token).build()

    # 1. Command Handlers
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
