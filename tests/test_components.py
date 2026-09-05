"""Unit tests for NSAF Telegram Bot components."""

import unittest
from src.session_store import SessionStore
from src.utils import split_message
from src.nasf_prompt import NSAF_SYSTEM_INSTRUCTION, START_MESSAGE, HELP_MESSAGE
from src.bot import build_application


class TestNSAFComponents(unittest.TestCase):
    """Test suite for core components."""

    def test_prompt_content(self):
        """Verify prompt contains key knowledge points."""
        self.assertIn("National Social Assistance Fund", NSAF_SYSTEM_INSTRUCTION)
        self.assertIn("មូលនិធិជាតិជំនួយសង្គម", NSAF_SYSTEM_INSTRUCTION)
        self.assertIn("កញ្ចប់គ្រួសារ", NSAF_SYSTEM_INSTRUCTION)
        self.assertIn("ប័ណ្ណសមធម៌", NSAF_SYSTEM_INSTRUCTION)
        self.assertIn("https://nsaf.gov.kh", NSAF_SYSTEM_INSTRUCTION)
        self.assertTrue(len(START_MESSAGE) > 50)
        self.assertTrue(len(HELP_MESSAGE) > 50)

    def test_session_store_crud(self):
        """Verify session store manages keys and sessions correctly."""
        store = SessionStore()
        user_id = 998877

        # Key setting and retrieval
        self.assertIsNone(store.get_user_key(user_id))
        store.set_user_key(user_id, "test_api_key_123")
        self.assertEqual(store.get_user_key(user_id), "test_api_key_123")

        # Session storage
        dummy_session = {"chat_id": 1}
        store.set_session(user_id, dummy_session)
        self.assertEqual(store.get_session(user_id), dummy_session)

        # Reset session
        self.assertTrue(store.reset_session(user_id))
        self.assertIsNone(store.get_session(user_id))
        self.assertFalse(store.reset_session(user_id))

        # Clear key
        self.assertTrue(store.clear_user_key(user_id))
        self.assertIsNone(store.get_user_key(user_id))
        self.assertFalse(store.clear_user_key(user_id))

    def test_split_message(self):
        """Verify splitting logic for long messages."""
        # Short message
        short_msg = "សួស្តី NSAF"
        self.assertEqual(split_message(short_msg, max_length=100), [short_msg])

        # Empty message
        self.assertEqual(split_message(""), [])

        # Long message splitting
        long_paragraph = "កម្មវិធីជាតិជំនួយសង្គម\n\n" * 50
        chunks = split_message(long_paragraph, max_length=100)
        self.assertTrue(len(chunks) > 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 100)

    def test_build_application(self):
        """Verify application builds with handlers."""
        app = build_application(token="123456789:ABCdefGHIjklMNOpqrSTUvwxYZ123456789")
        self.assertIsNotNone(app)
        # Verify handlers registered
        handlers = app.handlers.get(0, [])
        self.assertTrue(len(handlers) >= 5)  # 5 CommandHandlers + 1 MessageHandler


if __name__ == "__main__":
    unittest.main()
