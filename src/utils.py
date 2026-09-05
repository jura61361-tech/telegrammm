"""Utility helper functions for NSAF Telegram Bot."""

from typing import List


def split_message(text: str, max_length: int = 4000) -> List[str]:
    """
    Split a long text message into chunks of up to `max_length` characters,
    preserving paragraph and line breaks when possible.
    """
    if not text:
        return []

    if len(text) <= max_length:
        return [text]

    chunks: List[str] = []
    remaining_text = text

    while remaining_text:
        if len(remaining_text) <= max_length:
            chunks.append(remaining_text)
            break

        # Slice candidate chunk
        candidate = remaining_text[:max_length]

        # Look for best split point in order: double newline, newline, space
        split_idx = candidate.rfind("\n\n")
        if split_idx == -1 or split_idx < max_length // 3:
            split_idx = candidate.rfind("\n")
        if split_idx == -1 or split_idx < max_length // 3:
            split_idx = candidate.rfind(" ")

        # If no sensible separator found, hard break at max_length
        if split_idx <= 0:
            split_idx = max_length

        chunk = remaining_text[:split_idx].strip()
        if chunk:
            chunks.append(chunk)

        remaining_text = remaining_text[split_idx:].lstrip()

    return chunks
