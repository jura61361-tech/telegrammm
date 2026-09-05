"""In-memory session and user API key store for NSAF Telegram Bot."""

import logging
from typing import Any, Optional

logger = logging.getLogger("nsaf_bot.session_store")


class SessionStore:
    """Manages in-memory storage for active Gemini chat sessions and custom user API keys."""

    def __init__(self) -> None:
        # Maps user_id (int) -> custom Gemini API Key (str)
        self._user_keys: dict[int, str] = {}
        # Maps user_id (int) -> active Gemini AsyncChat object
        self._chat_sessions: dict[int, Any] = {}

    def get_user_key(self, user_id: int) -> Optional[str]:
        """Retrieve custom Gemini API key for user, if any."""
        return self._user_keys.get(user_id)

    def set_user_key(self, user_id: int, api_key: str) -> None:
        """Set a custom Gemini API key for a user and reset their ongoing session."""
        self._user_keys[user_id] = api_key.strip()
        self.reset_session(user_id)
        logger.info(f"Custom Gemini API key set for user_id={user_id}.")

    def clear_user_key(self, user_id: int) -> bool:
        """Remove a custom Gemini API key for a user and reset their session."""
        had_key = user_id in self._user_keys
        if had_key:
            del self._user_keys[user_id]
            self.reset_session(user_id)
            logger.info(f"Custom Gemini API key cleared for user_id={user_id}.")
        return had_key

    def get_session(self, user_id: int) -> Optional[Any]:
        """Retrieve existing active chat session for user."""
        return self._chat_sessions.get(user_id)

    def set_session(self, user_id: int, chat_session: Any) -> None:
        """Store an active chat session for a user."""
        self._chat_sessions[user_id] = chat_session

    def reset_session(self, user_id: int) -> bool:
        """Clear the active chat session history for a user."""
        had_session = user_id in self._chat_sessions
        if had_session:
            del self._chat_sessions[user_id]
            logger.info(f"Chat session reset for user_id={user_id}.")
        return had_session

    def clear_all(self) -> None:
        """Clear all stored sessions and keys (useful for testing or shutdown)."""
        self._user_keys.clear()
        self._chat_sessions.clear()


# Global in-memory singleton session store
session_store = SessionStore()
