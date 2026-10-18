"""Specification content hashing utility for computing normalized 5-character SHA-256 hashes."""

from __future__ import annotations

import hashlib
import re
import string

PUNCTUATION_TABLE = str.maketrans("", "", string.punctuation)
WHITESPACE_PATTERN = re.compile(r"\s+")


def normalize_spec_text(*, text: str) -> str:
    """Normalize specification description text by stripping punctuation and collapsing whitespace.

    Args:
        text: Raw text string from specification feature description or constraint table cell.

    Returns:
        Cleaned, lowercased string with punctuation removed and whitespace collapsed.
    """
    cleaned = text.strip().lower()
    cleaned = cleaned.translate(PUNCTUATION_TABLE)
    return WHITESPACE_PATTERN.sub(" ", cleaned).strip()


def compute_spec_hash(*, text: str) -> str:
    """Compute the deterministic 5-character SHA-256 hash of a normalized specification text.

    Args:
        text: Raw text string to normalize and hash.

    Returns:
        5-character hexadecimal hash string.
    """
    normalized = normalize_spec_text(text=text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:5]
