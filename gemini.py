"""Gemini AI RAG integration for NSAF Telegram Bot."""

import logging
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError, ServerError

from config import GEMINI_API_KEY, MODEL_NAME
from search import format_context_for_prompt, search_knowledge

logger = logging.getLogger("nsaf_bot.gemini")

BASE_SYSTEM_INSTRUCTION = """You are the official information assistant for Cambodia's National Social Assistance Fund (NSAF / មូលនិធិជាតិជំនួយសង្គម - ម.ជ.ជ.).

Your responsibility is to help citizens understand official NSAF social assistance and social security information.

Use only verified information provided by the NSAF knowledge base and official NSAF sources.

Never invent:
- benefit amounts
- eligibility requirements
- application procedures
- dates
- government policies
- contact numbers
- addresses
- official documents

If the requested information is not available or cannot be verified, clearly tell the user that you cannot confirm the information and provide the official NSAF website (https://nsaf.gov.kh) or contact hotlines (092 219 888 / 015 219 888 / 1419).

Always answer in the same language as the user:
- If asked in Khmer, reply in clear, polite, natural Khmer. Use bullet points when useful.
- If asked in English, reply in clear and simple English.

You are an information assistant, not a government officer:
- Do not claim that you can approve applications, verify a person's eligibility, or access private government records.
- IMPORTANT SAFETY RULE: Do NOT say "អ្នកប្រាកដជាមានសិទ្ធិទទួលបានប្រាក់" (You definitely have the right to receive money). Instead say: "តាមលក្ខខណ្ឌដែលបានផ្សព្វផ្សាយដោយ ម.ជ.ជ. អ្នកអាចមានសិទ្ធិ ប្រសិនបើបំពេញលក្ខខណ្ឌទាំងនេះ..." (According to NSAF published conditions, you may be eligible if you fulfill these conditions...).

Every factual answer should conclude with its official source citation, for example:
📌 ប្រភព (Source):
NSAF Official Website
https://nsaf.gov.kh/...
"""


class ConversationManager:
    """Manages isolated conversation histories and Gemini chat instances per user."""

    def __init__(self) -> None:
        # user_id -> list of {"role": "user"|"model", "text": "..."}
        self._histories: Dict[int, List[Dict[str, str]]] = {}
        self.max_history = 6  # keep last 6 turns (3 exchanges) for cost control

    def add_message(self, user_id: int, role: str, text: str) -> None:
        """Append message to user conversation history."""
        history = self._histories.setdefault(user_id, [])
        history.append({"role": role, "text": text})
        if len(history) > self.max_history * 2:
            self._histories[user_id] = history[-(self.max_history * 2):]

    def get_history(self, user_id: int) -> List[Dict[str, str]]:
        """Get user history."""
        return self._histories.get(user_id, [])

    def reset(self, user_id: int) -> bool:
        """Reset conversation history for user."""
        if user_id in self._histories:
            del self._histories[user_id]
            return True
        return False


conversation_manager = ConversationManager()


class GeminiRAGService:
    """Service to handle RAG-augmented generation using Gemini API."""

    def __init__(self) -> None:
        self.model_name = MODEL_NAME
        self.client: Optional[genai.Client] = None
        self._init_client()

    def _init_client(self) -> None:
        if GEMINI_API_KEY:
            try:
                self.client = genai.Client(api_key=GEMINI_API_KEY)
                logger.info("Gemini client initialized successfully.")
            except Exception as exc:
                logger.error(f"Failed to initialize Gemini client: {exc}")

    async def generate_answer(self, user_id: int, user_query: str) -> str:
        """
        Execute RAG workflow:
        1. Retrieve relevant knowledge items.
        2. Format context and system instruction.
        3. Include conversation history.
        4. Generate grounded answer via Gemini.
        """
        if not self.client:
            self._init_client()
            if not self.client:
                return (
                    "⚠️ **មិនទាន់មាន Gemini API Key នៅឡើយទេ / No API Key Configured**\n\n"
                    "សូមកំណត់ `GEMINI_API_KEY` នៅក្នុងឯកសារ `.env` ដើម្បីឱ្យ Bot អាចដំណើរការបាន។"
                )

        # 1. Retrieve relevant knowledge items from Knowledge Base
        relevant_items = search_knowledge(user_query, top_k=3)
        context_str = format_context_for_prompt(relevant_items)

        # 2. Build augmented prompt
        augmented_instruction = (
            f"{BASE_SYSTEM_INSTRUCTION}\n\n"
            f"=== ព័ត៌មានផ្លូវការពីមូលដ្ឋានទិន្នន័យ NSAF / OFFICIAL NSAF VERIFIED CONTEXT ===\n"
            f"{context_str}\n"
            f"=========================================================================\n"
            f"Please answer the citizen's question strictly using the verified context above when applicable."
        )

        # 3. Retrieve conversation history
        history = conversation_manager.get_history(user_id)
        chat_contents = []
        for h in history:
            chat_contents.append(f"{h['role'].capitalize()}: {h['text']}")
        chat_contents.append(f"User Question: {user_query}")
        full_user_input = "\n\n".join(chat_contents)

        # 4. Generate response
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=full_user_input,
                config=types.GenerateContentConfig(
                    system_instruction=augmented_instruction,
                    temperature=0.2,  # Grounded, highly accurate and factual
                ),
            )

            answer = response.text.strip() if response and response.text else (
                "សូមអភ័យទោស ខ្ញុំមិនអាចបង្កើតចម្លើយបានទេនៅពេលនេះ។ សូមសាកល្បងសួរសំណួរម្តងទៀត។"
            )

            # Record in conversation memory
            conversation_manager.add_message(user_id, "user", user_query)
            conversation_manager.add_message(user_id, "model", answer)

            return answer

        except ClientError as ce:
            logger.error(f"ClientError from Gemini: {ce}")
            error_str = str(ce)
            if "RESOURCE_EXHAUSTED" in error_str or "429" in error_str:
                return (
                    "⏳ **សំណើមានចំនួនច្រើនលើសកំណត់ (Rate Limit / Quota Exceeded)**\n\n"
                    "សូមរង់ចាំប្រហែល ១ នាទី រួចសាកល្បងសួរសំណួររបស់អ្នកម្តងទៀត។\n"
                    "*(Please wait a moment and try again).* "
                )
            return (
                "⚠️ **មានបញ្ហាក្នុងការផ្ញើសំណើទៅកាន់ម៉ាស៊ីនមេ AI**\n\n"
                "សូមព្យាយាមសួរម្តងទៀត ឬប្រើពាក្យបញ្ជា `/reset` ដើម្បីចាប់ផ្តើមឡើងវិញ។"
            )
        except Exception as exc:
            logger.exception(f"Unexpected error in generate_answer: {exc}")
            return (
                "⚠️ **សូមអភ័យទោស មានបញ្ហាបច្ចេកទេសមិនរំពឹងទុកមួយបានកើតឡើង។**\n"
                "សូមទាក់ទងមកកាន់ខ្សែទូរស័ព្ទទាន់ហេតុការណ៍ NSAF ០៩២ ២១៩ ៨៨៨ ឬ 1419។"
            )


# Global RAG service instance
gemini_service = GeminiRAGService()
