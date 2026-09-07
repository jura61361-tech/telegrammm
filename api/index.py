"""Vercel Serverless Function entrypoint for NSAF Telegram Bot Webhook."""

import asyncio
import json
import logging
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Optional

# Ensure project root is on sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from telegram import Update
import config
from bot import build_application, setup_bot_commands
from knowledge_base import kb

logger = logging.getLogger("nsaf_bot.webhook")

_loop: Optional[asyncio.AbstractEventLoop] = None
_app = None


def get_event_loop() -> asyncio.AbstractEventLoop:
    """Get or create the global persistent asyncio event loop."""
    global _loop
    if _loop is None or _loop.is_closed():
        _loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_loop)
    return _loop


async def get_initialized_app():
    """Get or initialize the Telegram Application instance."""
    global _app
    if _app is None:
        _app = build_application()
        await _app.initialize()
        await _app.start()
        await setup_bot_commands(_app.bot)
        logger.info("Telegram Application initialized for webhook.")
    return _app


class handler(BaseHTTPRequestHandler):
    """Vercel Serverless HTTP handler for Telegram webhook."""

    def do_GET(self) -> None:
        """Health check endpoint to verify that the serverless function is online."""
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        health_info = {
            "status": "online",
            "service": "Cambodia NSAF Telegram AI Assistant (ម.ជ.ជ.)",
            "model": config.MODEL_NAME,
            "mode": "vercel_serverless_webhook",
            "knowledge_items_loaded": len(kb.get_all()),
            "has_telegram_token": bool(config.TELEGRAM_BOT_TOKEN),
            "has_gemini_key": bool(config.GEMINI_API_KEY),
        }
        self.wfile.write(json.dumps(health_info, ensure_ascii=False, indent=2).encode("utf-8"))

    def do_POST(self) -> None:
        """Handle incoming Telegram webhook updates (POST from Telegram servers)."""
        if config.WEBHOOK_SECRET:
            secret_header = self.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
            if secret_header != config.WEBHOOK_SECRET:
                self.send_response(403)
                self.end_headers()
                self.wfile.write(b"Forbidden: Invalid webhook secret")
                return

        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Bad Request: Empty request body")
            return

        body = self.rfile.read(content_length)
        try:
            update_data = json.loads(body.decode("utf-8"))
        except Exception as exc:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(f"Bad Request: Invalid JSON: {exc}".encode("utf-8"))
            return

        async def process() -> None:
            app = await get_initialized_app()
            update = Update.de_json(data=update_data, bot=app.bot)
            if update:
                await app.process_update(update)

        try:
            loop = get_event_loop()
            loop.run_until_complete(process())
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"ok": true}')
        except Exception as exc:
            logger.exception(f"Error processing Telegram webhook update: {exc}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(f"Internal Server Error: {exc}".encode("utf-8"))
