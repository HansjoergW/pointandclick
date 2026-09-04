"""Unit tests for pacframework.testing validation utilities."""

import json
from pathlib import Path

import pytest

from pacframework.testing.validators import (
    flatten_translation_dict,
    load_language_keys,
    validate_asset_catalog,
    validate_i18n_parity,
    validate_ink_knots,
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

    # Should pass without exception with manifest
    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")

    # Remove manifest to test directory auto-discovery branch
    (i18n_dir / "i18n_manifest.json").unlink()
    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en")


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


def test_validate_asset_catalog(tmp_path: Path) -> None:
    """Test validating asset database against Pydantic model and file presence checks."""
    # 1. Missing files
    with pytest.raises(FileNotFoundError, match="Asset schema not found"):
        validate_asset_catalog(assets_json_path=tmp_path / "assets.json", schema_path=tmp_path / "schema.json")

    schema_path = tmp_path / "asset.schema.json"
    schema_path.write_text("{}", encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="Asset database not found"):
        validate_asset_catalog(assets_json_path=tmp_path / "assets.json", schema_path=schema_path)

    # Valid asset database
    assets = {
        "assets": [
            {
                "asset_id": "bg1",
                "source_provider": "local",
                "file_path": "assets/bg.png",
                "type": "background",
                "license": "CC0",
            }
        ]
    }
    assets_path = tmp_path / "assets.json"
    assets_path.write_text(json.dumps(assets), encoding="utf-8")

    validate_asset_catalog(assets_json_path=assets_path, schema_path=schema_path)
    validate_asset_catalog(assets_json_path=assets_path)

    # Invalid payload (missing required field)
    invalid_assets = {"assets": [{"asset_id": "bg1"}]}
    invalid_path = tmp_path / "invalid_assets.json"
    invalid_path.write_text(json.dumps(invalid_assets), encoding="utf-8")
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        validate_asset_catalog(assets_json_path=invalid_path)


def test_validate_ink_knots(tmp_path: Path) -> None:
    """Test validating knot references in scenes against compiled story and error branches."""
    # 1. Missing story / scenes
    with pytest.raises(FileNotFoundError, match="Compiled story JSON not found"):
        validate_ink_knots(story_json_path=tmp_path / "story.json", scenes_dir=tmp_path / "scenes")

    # Valid Ink JSON structure generated by inkjs / Inkle
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"intro_knot": ["^Hello from Ink", "\n", "end", None]},
        ],
        "listDefs": {},
    }
    story_path = tmp_path / "main_story.json"
    story_path.write_text(json.dumps(story_data), encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="Scenes directory not found"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=tmp_path / "scenes")

    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    # Add scene with valid knot
    scene_valid = {
        "id": "room_1",
        "hotspots": [
            {"id": "npc", "actions": {"talk": "ink_knot:intro_knot"}},
        ],
    }
    (scenes_dir / "room_1.json").write_text(json.dumps(scene_valid), encoding="utf-8")
    (scenes_dir / "invalid.json").write_text("invalid json", encoding="utf-8")

    validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)

    # Add scene with missing knot
    scene_invalid = {
        "id": "room_2",
        "hotspots": [
            {"id": "door", "actions": {"open": "ink_knot:missing_knot"}},
        ],
    }
    (scenes_dir / "room_2.json").write_text(json.dumps(scene_invalid), encoding="utf-8")

    with pytest.raises(AssertionError, match="does not exist in story"):
        validate_ink_knots(story_json_path=story_path, scenes_dir=scenes_dir)
