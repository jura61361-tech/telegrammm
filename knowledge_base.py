"""NSAF Knowledge Base loader and manager."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("nsaf_bot.knowledge_base")

KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge"


class KnowledgeBase:
    """Loads and provides access to structured NSAF knowledge items."""

    def __init__(self, directory: Optional[Path] = None) -> None:
        self.directory = directory or KNOWLEDGE_DIR
        self._items: List[Dict[str, Any]] = []
        self._by_category: Dict[str, List[Dict[str, Any]]] = {}
        self.load()

    def load(self) -> None:
        """Load all JSON files in the knowledge directory."""
        self._items.clear()
        self._by_category.clear()

        if not self.directory.exists():
            logger.warning(f"Knowledge directory {self.directory} does not exist!")
            return

        for json_file in self.directory.glob("*.json"):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            self._items.append(item)
                            cat = item.get("category", "general")
                            self._by_category.setdefault(cat, []).append(item)
                    elif isinstance(data, dict):
                        self._items.append(data)
                        cat = data.get("category", "general")
                        self._by_category.setdefault(cat, []).append(data)
            except Exception as exc:
                logger.error(f"Error loading knowledge file {json_file.name}: {exc}")

        logger.info(f"Loaded {len(self._items)} knowledge items across {len(self._by_category)} categories.")

    def get_all(self) -> List[Dict[str, Any]]:
        """Return all knowledge items."""
        return self._items

    def get_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Return items matching a specific category."""
        return self._by_category.get(category, [])

    def get_categories(self) -> List[str]:
        """Return list of all categories."""
        return list(self._by_category.keys())


# Singleton instance
kb = KnowledgeBase()
