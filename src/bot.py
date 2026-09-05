"""Telegram Bot handlers and application setup for NSAF Assistant."""

import logging
from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from src import config
from src.gemini_service import gemini_service
from src.nasf_prompt import HELP_MESSAGE, START_MESSAGE
from src.session_store import session_store
from src.utils import split_message

logger = logging.getLogger("nsaf_bot.bot")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /start command."""
    if not update.message:
        return
    await update.message.reply_text(
        START_MESSAGE,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /help command."""
    if not update.message:
        return
    await update.message.reply_text(
        HELP_MESSAGE,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def setkey_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /setkey <API_KEY> command. Deletes user message to protect the key."""
    if not update.message:
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    message_id = update.message.message_id

    # Attempt to delete the message containing the API key for privacy/security
    try:
        await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception as exc:
        logger.debug(f"Could not delete /setkey message: {exc}")

    # Extract API key arguments
    args = context.args
    if not args or not args[0].strip():
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                "⚠️ **សូមបញ្ចូល API Key របស់អ្នក / Please provide your API Key**\n\n"
                "ទម្រង់ប្រើប្រាស់ (Usage):\n"
                "`/setkey <YOUR_GEMINI_API_KEY>`\n\n"
                "*សម្គាល់៖ សារដែលអ្នកផ្ញើមកនឹងត្រូវបានលុបចេញភ្លាមៗ ដើម្បីរក្សាការសម្ងាត់។*"
            ),
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    api_key = args[0].strip()
    session_store.set_user_key(user_id, api_key)

    masked_key = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "***"
    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            "✅ **បានរក្សាទុក Gemini API Key របស់អ្នកដោយជោគជ័យ!**\n"
            f"Key: `{masked_key}`\n\n"
            "🔒 *សាររបស់អ្នកត្រូវបានលុបចេញជាស្វ័យប្រវត្តិដើម្បីសុវត្ថិភាព។*\n"
            "ឥឡូវនេះ អ្នកអាចចាប់ផ្តើមសួរសំណួរអំពី NSAF បានហើយ! "
            "ប្រសិនបើចង់លុប Key ចេញ សូមប្រើ `/clearkey`។"
        ),
        parse_mode=ParseMode.MARKDOWN,
    )


async def clearkey_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /clearkey command."""
    if not update.message:
        return

    user_id = update.effective_user.id
    cleared = session_store.clear_user_key(user_id)

    if cleared:
        reply_text = (
            "🗑️ **បានលុប Gemini API Key ផ្ទាល់ខ្លួនរបស់អ្នកចេញរួចរាល់ហើយ។**\n"
            "ប្រសិនបើប្រព័ន្ធមាន Shared Key នោះអ្នកនៅតែអាចបន្តសួរបាន "
            "ឬអ្នកអាចកំណត់ Key ថ្មីតាមរយៈ `/setkey <API_KEY>`។"
        )
    else:
        reply_text = (
            "ℹ️ អ្នកមិនទាន់បានកំណត់ Custom API Key នៅឡើយទេ។ "
            "ពុំមានទិន្នន័យ Key ផ្ទាល់ខ្លួនដែលត្រូវលុបឡើយ។"
        )

    await update.message.reply_text(reply_text, parse_mode=ParseMode.MARKDOWN)


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /reset command to clear chat memory."""
    if not update.message:
        return

    user_id = update.effective_user.id
    session_store.reset_session(user_id)

    await update.message.reply_text(
        "🔄 **បានសម្អាតប្រវត្តិសន្ទនារបស់អ្នករួចរាល់ហើយ!**\n"
        "*(Your conversation history has been reset. You can now start a fresh topic!)*",
        parse_mode=ParseMode.MARKDOWN,
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for non-command text messages."""
    if not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    user_text = update.message.text.strip()

    # Send typing indicator while AI generates the response
    try:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
    except Exception as exc:
        logger.debug(f"Could not send typing action: {exc}")

    # Generate response from Gemini service
    response_text = await gemini_service.send_message(user_id=user_id, text=user_text)

    # Split message if it exceeds Telegram's length limit (4,000 chars safety margin)
    chunks = split_message(response_text, max_length=config.MAX_MESSAGE_LENGTH)

    for chunk in chunks:
        try:
            # First try sending with Markdown parsing
            await update.message.reply_text(
                chunk,
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=True,
            )
        except Exception as md_err:
            logger.warning(
                f"Markdown parsing failed for message chunk, falling back to plain text: {md_err}"
            )
            # Fallback to plain text if Markdown format is unclosed or invalid
            await update.message.reply_text(
                chunk,
                parse_mode=None,
                disable_web_page_preview=True,
            )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log the error and inform the user if possible."""
    logger.error(f"Exception while handling update: {context.error}", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "⚠️ **សូមអភ័យទោស មានបញ្ហាបច្ចេកទេសមួយបានកើតឡើង។**\n"
                "សូមសាកល្បងសួរម្តងទៀត ឬប្រើ `/reset` ដើម្បីចាប់ផ្តើមជាថ្មី។\n"
                "*(An unexpected error occurred. Please try again or use /reset)*",
                parse_mode=ParseMode.MARKDOWN,
            )
        except Exception:
            pass


def build_application(token: str = "") -> Application:
    """
    Construct and configure the Telegram Application instance with all handlers.
    Used by both local polling runner and Vercel serverless webhook.
    """
    bot_token = token or config.TELEGRAM_BOT_TOKEN
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN must be provided to build application.")

    app = ApplicationBuilder().token(bot_token).build()

    # Register command handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("setkey", setkey_command))
    app.add_handler(CommandHandler("clearkey", clearkey_command))
    app.add_handler(CommandHandler("reset", reset_command))

    # Register message handler for regular text (excluding commands)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Register global error handler
    app.add_error_handler(error_handler)

    return app
