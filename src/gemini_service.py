"""Gemini AI service module using official google-genai SDK."""

import logging
from typing import Optional, Tuple
from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError, ServerError

from src import config
from src.nasf_prompt import NSAF_SYSTEM_INSTRUCTION
from src.session_store import session_store

logger = logging.getLogger("nsaf_bot.gemini_service")


class GeminiService:
    """Service to manage multi-turn chat sessions with Gemini 2.5 Flash."""

    def __init__(self) -> None:
        self.system_instruction = NSAF_SYSTEM_INSTRUCTION
        self.model_name = config.MODEL_NAME

    def _resolve_api_key(self, user_id: int) -> Optional[str]:
        """Resolve the effective API key for the user (custom key or environment default)."""
        custom_key = session_store.get_user_key(user_id)
        if custom_key:
            return custom_key
        if config.GEMINI_API_KEY:
            return config.GEMINI_API_KEY
        return None

    def _get_or_create_chat(self, user_id: int) -> Tuple[Optional[object], Optional[str]]:
        """
        Get existing chat session for user or initialize a new one.
        Returns (chat_session, error_message).
        """
        api_key = self._resolve_api_key(user_id)
        if not api_key:
            error_msg = (
                "⚠️ **មិនទាន់មាន Gemini API Key នៅឡើយទេ / No API Key Found**\n\n"
                "សូមកំណត់ API Key ផ្ទាល់ខ្លួនរបស់អ្នកដោយប្រើពាក្យបញ្ជា:\n"
                "`/setkey <YOUR_GEMINI_API_KEY>`\n\n"
                "អ្នកអាចទទួលបាន API Key ដោយឥតគិតថ្លៃនៅ:\n"
                "https://aistudio.google.com/\n\n"
                "*(Please provide your Gemini API key using `/setkey <API_KEY>`)*"
            )
            return None, error_msg

        # Check if active session already exists in memory
        active_chat = session_store.get_session(user_id)
        if active_chat is not None:
            return active_chat, None

        # Create new AsyncChat session
        try:
            client = genai.Client(api_key=api_key)
            new_chat = client.aio.chats.create(
                model=self.model_name,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_instruction,
                    temperature=0.3,  # Objective, factual and reliable for government policy
                ),
            )
            session_store.set_session(user_id, new_chat)
            logger.info(f"Created new Gemini AsyncChat session for user_id={user_id}")
            return new_chat, None
        except Exception as exc:
            logger.error(f"Error initializing chat session for user_id={user_id}: {exc}")
            return None, (
                "❌ **បរាជ័យក្នុងការចាប់ផ្តើមការសន្ទនា / Failed to initialize session**\n\n"
                f"បញ្ហា៖ {exc}\n"
                "សូមពិនិត្យមើល API Key ឬប្រើ `/reset` ដើម្បីសាកល្បងម្តងទៀត។"
            )

    async def send_message(self, user_id: int, text: str = "", user_text: str = "") -> str:
        """
        Send a user message to Gemini chat session and return response text.
        Handles rate limits, invalid keys, and general exceptions gracefully.
        """
        message_to_send = (text or user_text).strip()
        chat, error = self._get_or_create_chat(user_id)
        if error:
            return error

        try:
            response = await chat.send_message(message_to_send)
            if response and response.text:
                return response.text.strip()
            return "សូមអភ័យទោស ខ្ញុំមិនអាចបង្កើតចម្លើយបានទេនៅពេលនេះ។ សូមសាកល្បងសួរម្តងទៀត។"

        except ClientError as ce:
            logger.error(f"ClientError from Gemini for user_id={user_id}: {ce}")
            error_str = str(ce)
            if "API_KEY_INVALID" in error_str or "API key not valid" in error_str:
                session_store.reset_session(user_id)
                return (
                    "⚠️ **Gemini API Key មិនត្រឹមត្រូវ ឬផុតកំណត់ / Invalid API Key**\n\n"
                    "សូមពិនិត្យ និងកំណត់ Key ថ្មីតាមរយៈ:\n"
                    "`/setkey <YOUR_VALID_API_KEY>`\n"
                    "ឬទាក់ទងអ្នកគ្រប់គ្រងប្រព័ន្ធ។"
                )
            if "RESOURCE_EXHAUSTED" in error_str or "429" in error_str:
                return (
                    "⏳ **សំណើមានចំនួនច្រើនលើសកំណត់ (Quota / Rate Limit Exceeded)**\n\n"
                    "សូមរង់ចាំប្រហែល ១ នាទី រួចសាកល្បងសួរសំណួររបស់អ្នកម្តងទៀត។\n"
                    "*(Please wait a moment and try again).* "
                )
            return (
                "⚠️ **មានបញ្ហាក្នុងការផ្ញើសំណើ (Client Error)**\n\n"
                f"{error_str}\n"
                "សូមប្រើ `/reset` ដើម្បីចាប់ផ្តើមជាថ្មី ឬកំណត់ API Key ឡើងវិញ។"
            )

        except ServerError as se:
            logger.error(f"ServerError from Gemini for user_id={user_id}: {se}")
            return (
                "⚠️ **ម៉ាស៊ីនមេ Gemini កំពុងជួបបញ្ហារអាក់រអួល (Server Error)**\n\n"
                "សូមរង់ចាំបន្តិច រួចសាកល្បងសួរម្តងទៀត។ ប្រសិនបើបន្ទាន់ សូមទាក់ទងខ្សែទូរស័ព្ទទាន់ហេតុការណ៍ NSAF 1419។"
            )

        except APIError as ae:
            logger.error(f"APIError from Gemini for user_id={user_id}: {ae}")
            return (
                f"⚠️ **Gemini API Error:** {ae}\n\n"
                "សូមពិនិត្យការតភ្ជាប់អ៊ីនធឺណិត ឬប្រើ `/reset` ដើម្បីសាកល្បងម្តងទៀត។"
            )

        except Exception as exc:
            logger.exception(f"Unexpected error in send_message for user_id={user_id}: {exc}")
            return (
                "⚠️ **មានបញ្ហាបច្ចេកទេសមិនរំពឹងទុកមួយបានកើតឡើង / Unexpected Error**\n\n"
                "សូមសាកល្បងសួរម្តងទៀត ឬប្រើ `/reset` ដើម្បីសម្អាតប្រវត្តិសន្ទនា។"
            )


# Global instance
gemini_service = GeminiService()
