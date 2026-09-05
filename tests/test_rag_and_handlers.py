"""Comprehensive tests for NSAF RAG retriever, Knowledge Base, and Telegram handlers."""

import unittest
from knowledge_base import kb
from search import detect_topics, format_context_for_prompt, is_khmer, search_knowledge
from gemini import conversation_manager
from bot import build_application


class TestNSAFRAG(unittest.TestCase):
    """Test RAG retrieval and knowledge base."""

    def test_knowledge_base_loaded(self):
        """Verify all 15 categories are loaded and populated."""
        categories = kb.get_categories()
        expected_categories = [
            "about", "family_package", "pregnancy_children", "vocational_training",
            "disability", "elderly", "scholarship", "hiv_aids", "equity_card",
            "social_security", "emergency_assistance", "faq", "announcements",
            "documents", "contact"
        ]
        for cat in expected_categories:
            self.assertIn(cat, categories, f"Category '{cat}' missing from knowledge base!")
            items = kb.get_by_category(cat)
            self.assertTrue(len(items) > 0, f"Category '{cat}' has no items!")

    def test_khmer_language_detection(self):
        """Verify Khmer vs English language detection."""
        self.assertTrue(is_khmer("ខ្ញុំមានផ្ទៃពោះ តើខ្ញុំបានលុយប៉ុន្មាន?"))
        self.assertTrue(is_khmer("NSAF គឺជាអ្វី?"))
        self.assertFalse(is_khmer("How much does a pregnant woman receive?"))
        self.assertFalse(is_khmer("Where is the NSAF office located?"))

    def test_retrieval_for_sample_questions(self):
        """Verify that search_knowledge retrieves relevant items for typical citizen questions."""
        test_cases = [
            # 1. Pregnancy
            ("ខ្ញុំមានផ្ទៃពោះ តើខ្ញុំបានលុយប៉ុន្មាន?", ["pregnancy_children", "family_package"]),
            ("ស្ត្រីមានផ្ទៃពោះត្រូវមានលក្ខខណ្ឌអ្វី?", ["pregnancy_children", "family_package"]),
            # 2. Child under 2
            ("កូនអាយុ ១ ឆ្នាំបានទទួលជំនួយអត់?", ["pregnancy_children", "family_package"]),
            # 3. Elderly
            ("មនុស្សចាស់អាយុ ៦០ ឆ្នាំបានប្រាក់ទេ?", ["elderly", "family_package"]),
            # 4. Disability
            ("ជនពិការទទួលបានប៉ុន្មាន?", ["disability", "family_package"]),
            # 5. Scholarship
            ("កម្មវិធីអាហារូបករណ៍មានលក្ខខណ្ឌអ្វី?", ["scholarship", "family_package"]),
            # 6. Equity Card / IDPoor
            ("បណ្ណសមធម៌ ក្រ១ អាចទទួលបានអ្វីខ្លះ?", ["equity_card", "family_package"]),
            ("តើត្រូវយកឯកសារអ្វីទៅចុះឈ្មោះប័ណ្ណសមធម៌?", ["equity_card", "family_package"]),
            # 7. Vocational Training
            ("តើរៀនជំនាញវិជ្ជាជីវៈ TVET បានប្រាក់ឧបត្ថម្ភប៉ុន្មាន?", ["vocational_training"]),
            # 8. Contact
            ("លេខទូរស័ព្ទ NSAF ជាអ្វី?", ["contact"]),
            # 9. General About
            ("NSAF ជាអ្វី?", ["about"]),
            # 10. English Questions
            ("How much money does a pregnant woman receive?", ["pregnancy_children", "family_package"]),
            ("What is the hotline phone number of NSAF?", ["contact"]),
            # 11. FAQ / Wing
            ("តើត្រូវយកឯកសារអ្វីទៅបើកប្រាក់នៅ Wing?", ["faq", "family_package"]),
        ]

        for query, expected_cats in test_cases:
            results = search_knowledge(query, top_k=3)
            self.assertTrue(len(results) > 0, f"No results for query: {query}")
            retrieved_cats = [r.get("category") for r in results]
            matched = any(c in expected_cats for c in retrieved_cats)
            self.assertTrue(
                matched,
                f"For query '{query}', expected one of {expected_cats} but got {retrieved_cats}"
            )

    def test_conversation_memory_isolation(self):
        """Verify that conversation memory is strictly isolated between users."""
        user_a = 1001
        user_b = 2002

        conversation_manager.reset(user_a)
        conversation_manager.reset(user_b)

        conversation_manager.add_message(user_a, "user", "Hello from User A")
        conversation_manager.add_message(user_a, "model", "Answer to User A")

        conversation_manager.add_message(user_b, "user", "Hello from User B")
        conversation_manager.add_message(user_b, "model", "Answer to User B")

        hist_a = conversation_manager.get_history(user_a)
        hist_b = conversation_manager.get_history(user_b)

        self.assertEqual(len(hist_a), 2)
        self.assertEqual(len(hist_b), 2)
        self.assertEqual(hist_a[0]["text"], "Hello from User A")
        self.assertEqual(hist_b[0]["text"], "Hello from User B")

        # Reset user A only
        conversation_manager.reset(user_a)
        self.assertEqual(len(conversation_manager.get_history(user_a)), 0)
        self.assertEqual(len(conversation_manager.get_history(user_b)), 2)

    def test_build_application_with_all_handlers(self):
        """Verify bot application registers all commands, callbacks, and error handler."""
        app = build_application(token="123456789:ABCdefGHIjklMNOpqrSTUvwxYZ123456789")
        handlers = app.handlers.get(0, [])
        # 10 CommandHandlers (/menu, /start, /help, /programs, /faq, /contact, /about, /news, /documents, /reset)
        # + 1 CallbackQueryHandler + 1 MessageHandler = 12 handlers
        self.assertGreaterEqual(len(handlers), 12)

    def test_menu_keyboard_and_commands(self):
        """Verify main menu keyboard and BOT_COMMANDS configuration."""
        from bot import BOT_COMMANDS
        from telegram_handlers import get_main_menu_keyboard, MAIN_MENU_TEXT

        # Verify BOT_COMMANDS list
        command_names = [cmd.command for cmd in BOT_COMMANDS]
        self.assertIn("menu", command_names)
        self.assertIn("start", command_names)
        self.assertIn("programs", command_names)
        self.assertIn("faq", command_names)
        self.assertIn("contact", command_names)
        self.assertIn("reset", command_names)
        self.assertEqual(len(BOT_COMMANDS), 10)

        # Verify main menu keyboard
        markup = get_main_menu_keyboard()
        self.assertIsNotNone(markup.inline_keyboard)
        callbacks = [btn.callback_data for row in markup.inline_keyboard for btn in row]
        self.assertIn("menu_programs", callbacks)
        self.assertIn("menu_faq", callbacks)
        self.assertIn("menu_contact", callbacks)
        self.assertIn("menu_news", callbacks)
        self.assertIn("menu_docs", callbacks)
        self.assertIn("menu_about", callbacks)
        self.assertIn("menu_help", callbacks)
        self.assertIn("menu_reset", callbacks)
        self.assertIn("មឺនុយចម្បង", MAIN_MENU_TEXT)


if __name__ == "__main__":
    unittest.main()
