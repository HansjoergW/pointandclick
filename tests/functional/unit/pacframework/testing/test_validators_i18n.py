"""Unit tests for pacframework.testing i18n validation utilities."""

import json
from pathlib import Path

import pytest

from pacframework.testing.validators_i18n import (
    flatten_translation_dict,
    load_language_keys,
    validate_i18n_parity,
)


def test_flatten_translation_dict() -> None:
    """Test recursive dictionary flattening with nested keys."""
    raw = {
        "menu": {
            "title": "Start Game",
            "settings": {"audio": "Volume", "nested": {"text": "Nested Value"}},
        },
        "simple": "Hello",
    }
    flattened = flatten_translation_dict(data=raw)
    assert flattened == {
        "menu.title": "Start Game",
        "menu.settings.audio": "Volume",
        "menu.settings.nested": "Nested Value",
        "simple": "Hello",
    }


def test_load_language_keys(tmp_path: Path) -> None:
    """Test loading and merging keys from multiple JSON files in a language directory."""
    lang_dir = tmp_path / "en"
    assert load_language_keys(lang_dir=lang_dir) == {}

    lang_dir.mkdir()
    (lang_dir / "general.json").write_text(json.dumps({"greeting": "Hello"}), encoding="utf-8")
    (lang_dir / "items.json").write_text(json.dumps({"items": {"key": "Brass Key"}}), encoding="utf-8")
    (lang_dir / "invalid.json").write_text("invalid json", encoding="utf-8")

    keys = load_language_keys(lang_dir=lang_dir)
    assert keys == {
        "greeting": "Hello",
        "items.key": "Brass Key",
    }


@pytest.mark.feature("F-FW-I18N-004", hash="5e578")
@pytest.mark.constraint("F-FW-I18N-004-C-001", hash="9babf")
def test_validate_i18n_parity_success(tmp_path: Path) -> None:
    """Test successful parity validation across multiple languages with and without manifest."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    de_dir = i18n_dir / "de"
    en_dir.mkdir(parents=True)
    de_dir.mkdir(parents=True)

    manifest = {"default_language": "en", "languages": [{"code": "en"}, {"code": "de"}]}
    (i18n_dir / "i18n_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    (en_dir / "dialog.json").write_text(json.dumps({"msg": "Welcome"}), encoding="utf-8")
    (de_dir / "dialog.json").write_text(json.dumps({"msg": "Willkommen"}), encoding="utf-8")

    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # Remove manifest to test directory auto-discovery branch
    (i18n_dir / "i18n_manifest.json").unlink()
    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")


@pytest.mark.constraint("F-FW-I18N-004-C-002", hash="b2849")
@pytest.mark.constraint("F-FW-I18N-004-C-003", hash="b9bbc")
def test_validate_i18n_parity_errors(tmp_path: Path) -> None:
    """Test error handling in validate_i18n_parity."""
    # 1. Non-existent root directory
    with pytest.raises(FileNotFoundError, match="Localization directory not found"):
        validate_i18n_parity(i18n_dir=tmp_path / "non_existent")

    # 2. Missing default language directory
    i18n_dir = tmp_path / "i18n_err"
    i18n_dir.mkdir()
    with pytest.raises(FileNotFoundError, match="Default translation directory not found"):
        validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # 3. Empty default language catalogue
    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    with pytest.raises(ValueError, match="Default language 'en' translation catalogue is empty"):
        validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # 4. Target language missing directory
    (en_dir / "msg.json").write_text(json.dumps({"key": "val"}), encoding="utf-8")
    manifest = {"default_language": "en", "languages": [{"code": "en"}, {"code": "de"}]}
    (i18n_dir / "i18n_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="Target language directory missing"):
        validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # 5. Missing keys in target language
    de_dir = i18n_dir / "de"
    de_dir.mkdir()
    (de_dir / "msg.json").write_text(json.dumps({"other": "val"}), encoding="utf-8")
    with pytest.raises(AssertionError, match="missing keys"):
        validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # 6. Extra keys in target language
    (de_dir / "msg.json").write_text(json.dumps({"key": "val", "extra": "extra_val"}), encoding="utf-8")
    with pytest.raises(AssertionError, match="extra keys"):
        validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")
