"""Unit tests for specification text normalization and hashing (ase_compliance.governance.spec.hasher)."""

from __future__ import annotations

from tools.ase_compliance.governance.spec.hasher import compute_spec_hash, normalize_spec_text


def test_normalize_spec_text_lowercasing_and_whitespace() -> None:
    """Validate that text normalization converts to lower case and collapses whitespace."""
    raw = "  The User   can toggle \n  visibility of   the foreground  layer.  "
    normalized = normalize_spec_text(text=raw)
    assert normalized == "the user can toggle visibility of the foreground layer"


def test_normalize_spec_text_removes_punctuation() -> None:
    """Validate that all punctuation is stripped from text during normalization."""
    raw = "Hello, world! (This is a test: [feature-1] & constraint-2.)"
    normalized = normalize_spec_text(text=raw)
    assert normalized == "hello world this is a test feature1 constraint2"


def test_compute_spec_hash_length_and_determinism() -> None:
    """Validate that computed hash is 5 characters long and deterministic regardless of whitespace/casing."""
    raw1 = "The user can toggle the visibility of the canvas foreground layer."
    raw2 = "  the  user can toggle the visibility of the canvas foreground layer! \n"

    hash1 = compute_spec_hash(text=raw1)
    hash2 = compute_spec_hash(text=raw2)

    assert len(hash1) == 5
    assert hash1 == hash2
    assert hash1.isalnum()


def test_compute_spec_hash_different_texts_produce_different_hashes() -> None:
    """Validate that different feature descriptions produce different hashes."""
    hash_a = compute_spec_hash(text="Visibility state must persist across canvas redraws.")
    hash_b = compute_spec_hash(text="Visibility state resets on application reload.")
    assert hash_a != hash_b
