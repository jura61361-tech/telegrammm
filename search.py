"""Search and retrieval module for NSAF Knowledge Base."""

import re
from typing import Any, Dict, List, Tuple
from knowledge_base import kb

KHMER_REGEX = re.compile(r"[\u1780-\u17FF]")

# Topic keyword mappings (Khmer & English)
TOPIC_KEYWORDS = {
    "pregnancy_children": [
        "មានផ្ទៃពោះ", "ពពោះ", "ឆ្លងទន្លេ", "សម្រាលកូន", "សម្រាល", "ទើបកើត", "កើត", "កូនតូច", "កូន", "កុមារ", "ទារក", "សៀវភៅផ្កាឈូក", "មាតា", "២ឆ្នាំ", "2ឆ្នាំ",
        "pregnant", "pregnancy", "child", "children", "baby", "infant", "maternal", "birth", "newborn"
    ],
    "disability": [
        "ពិការ", "ពិការភាព", "ជនពិការ", "disabled", "disability", "handicapped"
    ],
    "elderly": [
        "ចាស់", "ចាស់ជរា", "មនុស្សចាស់", "៦០", "60", "យាយ", "តា", "elderly", "old age", "senior", "aging"
    ],
    "scholarship": [
        "អាហារូបករណ៍", "សិស្ស", "ចូលរៀន", "រៀន", "សាលា", "បឋម", "អនុវិទ្យាល័យ", "វិទ្យាល័យ",
        "scholarship", "student", "study", "school", "education"
    ],
    "vocational_training": [
        "វិជ្ជាជីវៈ", "បច្ចេកទេស", "tvet", "TVET", "រៀនជំនាញ", "បណ្តុះបណ្តាល",
        "vocational", "technical training", "skill"
    ],
    "equity_card": [
        "ប័ណ្ណសមធម៌", "បណ្ណសមធម៌", "ប័ណ្ណ", "បណ្ណ", "សមធម៌", "ក្រ១", "ក្រ២", "ក្រីក្រ", "ក្រ", "idpoor", "IDPoor",
        "equity card", "poor card", "poverty"
    ],
    "family_package": [
        "កញ្ចប់គ្រួសារ", "កញ្ចប់", "គ្រួសារ", "ឧបត្ថម្ភគោល", "៣៤០០០", "34000",
        "family package", "family", "household"
    ],
    "hiv_aids": [
        "អេដស៍", "មេរោគអេដស៍", "hiv", "aids", "HIV", "AIDS"
    ],
    "faq": [
        "បើកប្រាក់", "ដកប្រាក់", "បើកលុយ", "ដកលុយ", "វីង", "Wing", "wing", "sms", "SMS", "កូដ", "ផុតកំណត់",
        "withdraw", "cash", "how to get", "receive money"
    ],
    "contact": [
        "ទូរស័ព្ទ", "លេខ", "ទំនាក់ទំនង", "អាសយដ្ឋាន", "អ៊ីម៉ែល", "ហតឡាញ", "ទីស្នាក់ការ", "សាលាឃុំ",
        "phone", "contact", "hotline", "address", "email", "call", "office"
    ],
    "about_nsaf": [
        "nsaf", "NSAF", "ម.ជ.ជ.", "ជាអ្វី", "បង្កើត", "បេសកកម្ម", "ចក្ខុវិស័យ",
        "about", "what is nsaf", "history", "mission", "vision"
    ],
    "documents": [
        "អនុក្រឹត្យ", "ច្បាប់", "ប្រកាស", "សារាចរ", "លិខិតបទដ្ឋាន",
        "decree", "sub-decree", "law", "document", "regulation"
    ],
    "social_security": [
        "សោធន", "និវត្តន៍", "ចូលនិវត្តន៍", "អតីតយុទ្ធជន", "មន្ត្រីរាជការ",
        "pension", "veteran", "civil servant"
    ],
    "emergency_assistance": [
        "ទឹកជំនន់", "អតិផរណា", "គ្រោះអាសន្ន", "កូវីដ",
        "flood", "inflation", "emergency", "crisis", "disaster"
    ]
}


def is_khmer(text: str) -> bool:
    """Check if the text primarily contains Khmer script."""
    return bool(KHMER_REGEX.search(text))


def detect_topics(query: str) -> List[str]:
    """Identify matching categories based on query terms."""
    q_lower = query.lower()
    matched_topics = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in q_lower:
                matched_topics.append(topic)
                break
    return matched_topics


def search_knowledge(query: str, top_k: int = 4) -> List[Dict[str, Any]]:
    """
    Search knowledge items matching the query using keyword & topic scoring.
    Returns the top_k most relevant knowledge items.
    """
    items = kb.get_all()
    if not items:
        return []

    query_lower = query.lower()
    detected_topics = detect_topics(query)

    scored_items: List[Tuple[float, Dict[str, Any]]] = []

    for item in items:
        score = 0.0
        cat = item.get("category", "")
        title = item.get("title", "").lower()
        question = item.get("question", "").lower()
        answer = item.get("answer", "").lower()

        # Category match
        if cat in detected_topics:
            score += 10.0

        # Exact query match
        if query_lower in question:
            score += 15.0
        if query_lower in title:
            score += 10.0

        # Token overlap
        tokens = query_lower.split()
        for token in tokens:
            if len(token) < 2:
                continue
            if token in question:
                score += 3.0
            if token in title:
                score += 2.0
            if token in answer:
                score += 1.0

        if score > 0:
            scored_items.append((score, item))

    # Sort descending by score
    scored_items.sort(key=lambda x: x[0], reverse=True)

    results = [item for _, item in scored_items[:top_k]]

    # If no specific matches found, fall back to family_package & contact items
    if not results:
        results = (kb.get_by_category("family_package")[:2] +
                   kb.get_by_category("contact")[:1])

    return results


def format_context_for_prompt(items: List[Dict[str, Any]]) -> str:
    """Format retrieved knowledge items into prompt context with citations."""
    if not items:
        return "No specific knowledge items found."

    context_parts = []
    for i, item in enumerate(items, 1):
        context_parts.append(
            f"--- [ឯកសារយោងទី {i} / Reference {i}] ---\n"
            f"ចំណងជើង (Title): {item.get('title')}\n"
            f"សំណួរគំរូ (Question): {item.get('question')}\n"
            f"ចម្លើយផ្លូវការ (Official Answer): {item.get('answer')}\n"
            f"ប្រភពផ្លូវការ (Source): {item.get('source_title')} ({item.get('source_url')})\n"
        )
    return "\n".join(context_parts)
