"""Configuration module for NSAF Telegram AI Bot."""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(dotenv_path=BASE_DIR / ".env")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, LOG_LEVEL, logging.INFO)
)
logger = logging.getLogger("nsaf_bot")

# Secrets and Tokens
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "").strip()

# Model and Constraints
MODEL_NAME: str = os.getenv("GEMINI_MODEL", "gemini-3.6-flash").strip()
MAX_MESSAGE_LENGTH: int = 4000


def validate_config(require_telegram: bool = True) -> None:
    """Validate core configurations."""
    if require_telegram and not TELEGRAM_BOT_TOKEN:
        logger.warning("TELEGRAM_BOT_TOKEN is not configured! Please define it in your .env file.")
    if not GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY is not configured! Gemini AI responses will not work without an API key.")
