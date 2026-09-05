"""Configuration module for NSAF Telegram Bot."""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file
load_dotenv(dotenv_path=BASE_DIR / ".env")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, LOG_LEVEL, logging.INFO)
)
logger = logging.getLogger("nsaf_bot")

# Environment Variables
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "").strip()

# Gemini AI Model Configuration
MODEL_NAME: str = os.getenv("GEMINI_MODEL", "gemini-flash-latest").strip()

# Telegram Message Limit (Telegram default is 4096, keep safety margin at 4000)
MAX_MESSAGE_LENGTH: int = 4000


def validate_config(require_telegram: bool = True) -> None:
    """Validate core configurations."""
    if require_telegram and not TELEGRAM_BOT_TOKEN:
        logger.warning(
            "TELEGRAM_BOT_TOKEN is not set! Please define it in your .env file."
        )
    if not GEMINI_API_KEY:
        logger.info(
            "Default GEMINI_API_KEY is not set. Users will need to use /setkey to provide their own Gemini API key."
        )
