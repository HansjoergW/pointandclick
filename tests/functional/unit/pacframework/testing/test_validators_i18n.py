"""Unit tests for pacframework.testing i18n validation utilities."""

import json
from pathlib import Path

import pytest

from pacframework.testing.validators_i18n import (
    flatten_translation_dict,
    load_language_keys,
    validate_i18n_key_references,
    validate_i18n_no_duplicate_keys,
    validate_i18n_parity,
    validate_i18n_values_and_placeholders,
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


@pytest.mark.feature("F-FW-TESTING-003", hash="8191c")
@pytest.mark.constraint("F-FW-TESTING-003-C-001", hash="6d74c")
def test_validate_i18n_no_duplicate_keys(tmp_path: Path) -> None:
    """Test detecting duplicate flattened keys across files in the same language."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    en_dir.mkdir(parents=True)
    (en_dir / "a.json").write_text(json.dumps({"dialogue.a": "One"}), encoding="utf-8")
    (en_dir / "b.json").write_text(json.dumps({"dialogue.b": "Two"}), encoding="utf-8")

    validate_i18n_no_duplicate_keys(i18n_dir=i18n_dir, default_language="en")

    (en_dir / "b.json").write_text(json.dumps({"dialogue.a": "Duplicate"}), encoding="utf-8")
    with pytest.raises(AssertionError, match=r"Duplicate key 'dialogue\.a'"):
        validate_i18n_no_duplicate_keys(i18n_dir=i18n_dir, default_language="en")


@pytest.mark.constraint("F-FW-TESTING-003-C-002", hash="cd32e")
def test_validate_i18n_values_and_placeholders(tmp_path: Path) -> None:
    """Test empty/None translation values and placeholder token parity."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    de_dir = i18n_dir / "de"
    en_dir.mkdir(parents=True)
    de_dir.mkdir(parents=True)

    (en_dir / "msg.json").write_text(json.dumps({"greet": "Hello {name}!"}), encoding="utf-8")
    (de_dir / "msg.json").write_text(json.dumps({"greet": "Hallo {name}!"}), encoding="utf-8")
    validate_i18n_values_and_placeholders(i18n_dir=i18n_dir, default_language="en")

    # Placeholder mismatch
    (de_dir / "msg.json").write_text(json.dumps({"greet": "Hallo {user}!"}), encoding="utf-8")
    with pytest.raises(AssertionError, match="placeholder mismatch"):
        validate_i18n_values_and_placeholders(i18n_dir=i18n_dir, default_language="en")

    # Empty string value
    (de_dir / "msg.json").write_text(json.dumps({"greet": "   "}), encoding="utf-8")
    with pytest.raises(AssertionError, match="empty or non-string value"):
        validate_i18n_values_and_placeholders(i18n_dir=i18n_dir, default_language="en")


@pytest.mark.constraint("F-FW-TESTING-003-C-003", hash="f0f7b")
def test_validate_i18n_key_references(tmp_path: Path) -> None:
    """Test cross-reference validation from scenes, items, and Ink to default i18n catalog."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    en_dir.mkdir(parents=True)
    (en_dir / "all.json").write_text(
        json.dumps(
            {
                "scene.street.door.name": "Door",
                "scene.street.door.look": "A wooden door.",
                "scene.street.npc.name": "Guard",
                "scene.street.cs.line": "Welcome!",
                "item.key.name": "Key",
                "item.key.description": "Rusty key.",
                "dialogue.street.greet": "Hello there.",
            }
        ),
        encoding="utf-8",
    )

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()
    scene_data = {
        "id": "room_street",
        "hotspots": [{"id": "door", "name": "scene.street.door.name", "actions": {"look": "scene.street.door.look"}}],
        "scenery": {"drawings": [{"id": "guard", "hotspot": {"name": "scene.street.npc.name", "actions": {}}}]},
        "cutscenes": {
            "intro": [{"action": "parallel", "steps": [{"action": "start_dialog", "dialog": "scene.street.cs.line"}]}]
        },
    }
    (scenes_dir / "room_street.json").write_text(json.dumps(scene_data), encoding="utf-8")

    items_path = tmp_path / "items.json"
    items_path.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "item.key.name", "description": "item.key.description"}]}),
        encoding="utf-8",
    )

    ink_path = tmp_path / "main_story.ink"
    ink_path.write_text("=== greet ===\ndialogue.street.greet\n-> END\n", encoding="utf-8")

    validate_i18n_key_references(
        i18n_dir=i18n_dir,
        default_language="en",
        scenes_dir=scenes_dir,
        items_path=items_path,
        story_ink_path=ink_path,
    )

    # Introduce a broken Ink dialogue key
    ink_path.write_text("=== greet ===\ndialogue.street.missing_key\n-> END\n", encoding="utf-8")
    with pytest.raises(AssertionError, match=r"dialogue\.street\.missing_key"):
        validate_i18n_key_references(
            i18n_dir=i18n_dir,
            default_language="en",
            scenes_dir=scenes_dir,
            items_path=items_path,
            story_ink_path=ink_path,
        )
