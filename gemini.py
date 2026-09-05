"""Gemini AI RAG integration for NSAF Telegram Bot with model fallback and resilient offline-safe knowledge responses."""

import logging
from typing import Any, Dict, List, Optional
from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError, ServerError

from config import GEMINI_API_KEY, MODEL_NAME
from search import format_context_for_prompt, search_knowledge

logger = logging.getLogger("nsaf_bot.gemini")

CANDIDATE_MODELS = [MODEL_NAME, "gemini-3.6-flash", "gemini-3.7-flash", "gemini-flash-lite-latest", "gemini-3-flash-preview"]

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


def format_direct_knowledge_response(items: List[Dict[str, Any]]) -> str:
    """Fallback to direct verified knowledge item when AI service is overloaded."""
    if not items:
        return (
            "ℹ️ សូមជម្រាបជូន៖ ព័ត៌មានលម្អិតអំពីប្រធានបទនេះ សូមចូលមើលគេហទំព័រផ្លូវការ NSAF "
            "https://nsaf.gov.kh ឬទាក់ទងមកកាន់ Hotline ០៩២ ២១៩ ៨៨៨ / 1419។"
        )
    top_item = items[0]
    return (
        f"📋 **{top_item.get('title')}**\n\n"
        f"{top_item.get('answer')}\n\n"
        f"📌 **ប្រភពផ្លូវការ:**\n"
        f"[{top_item.get('source_title')}]({top_item.get('source_url')})\n\n"
        f"*(សម្គាល់៖ ព័ត៌មានខាងលើដកស្រង់ដោយផ្ទាល់ពីមូលដ្ឋានទិន្នន័យ NSAF ផ្លូវការ)*"
    )


class ConversationManager:
    """Manages isolated conversation histories and Gemini chat instances per user."""

    def __init__(self) -> None:
        self._histories: Dict[int, List[Dict[str, str]]] = {}
        self.max_history = 6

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
    """Service to handle RAG-augmented generation with resilient fallbacks."""

    def __init__(self) -> None:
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
        2. Try generating via Gemini (with candidate models).
        3. Fall back gracefully to direct knowledge base if AI model is temporarily overloaded.
        """
        # 1. Retrieve relevant knowledge items from Knowledge Base
        relevant_items = search_knowledge(user_query, top_k=3)
        context_str = format_context_for_prompt(relevant_items)

        if not self.client:
            self._init_client()
            if not self.client:
                # If no Gemini key configured, return direct knowledge item
                return format_direct_knowledge_response(relevant_items)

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

        # 4. Generate response with candidate model fallback
        last_error = None
        for model in CANDIDATE_MODELS:
            try:
                response = await self.client.aio.models.generate_content(
                    model=model,
                    contents=full_user_input,
                    config=types.GenerateContentConfig(
                        system_instruction=augmented_instruction,
                        temperature=0.2,
                    ),
                )

                if response and response.text:
                    answer = response.text.strip()
                    # Record in conversation memory
                    conversation_manager.add_message(user_id, "user", user_query)
                    conversation_manager.add_message(user_id, "model", answer)
                    return answer

            except Exception as exc:
                last_error = exc
                logger.warning(f"Model {model} failed with error: {exc}. Trying fallback...")
                continue

        logger.error(f"All candidate models failed: {last_error}. Falling back to direct knowledge base.")
        # Fallback to direct verified knowledge item so citizen always receives a useful answer
        return format_direct_knowledge_response(relevant_items)


# Global RAG service instance
gemini_service = GeminiRAGService()
