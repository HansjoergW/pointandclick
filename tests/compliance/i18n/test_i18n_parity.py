"""Compliance test to ensure 100% key parity across all supported languages."""

import json
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
I18N_DIR = PROJECT_ROOT / "demo_game" / "assets" / "data" / "i18n"


def load_all_keys(lang_dir: Path) -> dict[str, str]:
    """Recursively collect all keys from a language directory."""
    keys: dict[str, str] = {}
    for json_file in lang_dir.rglob("*.json"):
        with open(json_file, encoding="utf-8") as f:
            data = json.load(f)

        def flatten(d: dict, prefix: str = "") -> None:
            for k, v in d.items():
                full_k = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    if "text" in v and isinstance(v["text"], str):
                        keys[full_k] = v["text"]
                    else:
                        flatten(v, full_k)
                elif isinstance(v, str):
                    keys[full_k] = v

        flatten(data)
    return keys


@pytest.mark.compliance("I18N-PAR-001")
def test_all_languages_have_key_parity() -> None:
    """Verify that de, es, and ja contain all keys present in the default language (en)."""
    en_dir = I18N_DIR / "en"
    assert en_dir.exists(), "English translation directory 'data/i18n/en' must exist"

    en_keys = set(load_all_keys(en_dir).keys())
    assert len(en_keys) > 0, "English translations must not be empty"

    languages = ["de", "es", "ja"]
    for lang in languages:
        lang_dir = I18N_DIR / lang
        assert lang_dir.exists(), f"Translation directory 'data/i18n/{lang}' must exist"
        lang_keys = set(load_all_keys(lang_dir).keys())

        missing = en_keys - lang_keys
        extra = lang_keys - en_keys

        assert not missing, f"Language '{lang}' is missing keys: {sorted(missing)}"
        assert not extra, f"Language '{lang}' has extra keys not in EN: {sorted(extra)}"
