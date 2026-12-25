"""Unit tests for LocalizationManager and i18n data models."""

from pathlib import Path

import pytest

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.i18n.models import I18nManifest, LanguageInfo


@pytest.mark.feature("F-FW-I18N-001", hash="41f42")
@pytest.mark.constraint("F-FW-I18N-001-C-001", hash="9b3f8")
@pytest.mark.constraint("F-FW-I18N-001-C-004", hash="8f43c")
def test_i18n_manifest_model() -> None:
    """Test serialization and defaults of I18nManifest model."""
    manifest = I18nManifest(
        default_language="en",
        languages=[
            LanguageInfo(code="en", name="English", english_name="English"),
            LanguageInfo(code="de", name="Deutsch", english_name="German"),
        ],
    )
    assert manifest.default_language == "en"
    assert len(manifest.languages) == 2
    assert manifest.languages[1].name == "Deutsch"


@pytest.mark.constraint("F-FW-I18N-001-C-002", hash="98b8b")
@pytest.mark.constraint("F-FW-I18N-001-C-003", hash="9339a")
def test_localization_manager_loads_manifest_and_resolves_keys(tmp_path: Path) -> None:
    """Test that LocalizationManager loads manifest and resolves strings."""
    i18n_dir = tmp_path / "i18n"
    i18n_dir.mkdir()

    manifest_json = """{
      "default_language": "en",
      "languages": [
        {"code": "en", "name": "English", "english_name": "English"},
        {"code": "de", "name": "Deutsch", "english_name": "German"},
        {"code": "es", "name": "Español", "english_name": "Spanish"},
        {"code": "ja", "name": "日本語", "english_name": "Japanese"}
      ]
    }"""
    (i18n_dir / "i18n_manifest.json").write_text(manifest_json, encoding="utf-8")

    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "ui.json").write_text('{"ui.inventory.title": "Inventory"}', encoding="utf-8")
    (en_dir / "items.json").write_text('{"item.key.name": "Rusty Key"}', encoding="utf-8")

    de_dir = i18n_dir / "de"
    de_dir.mkdir()
    (de_dir / "ui.json").write_text('{"ui.inventory.title": "Inventar"}', encoding="utf-8")
    (de_dir / "items.json").write_text('{"item.key.name": "Rostiger Schlüssel"}', encoding="utf-8")

    es_dir = i18n_dir / "es"
    es_dir.mkdir()
    (es_dir / "ui.json").write_text('{"ui.inventory.title": "Inventario"}', encoding="utf-8")
    (es_dir / "items.json").write_text('{"item.key.name": "Llave oxidada"}', encoding="utf-8")

    ja_dir = i18n_dir / "ja"
    ja_dir.mkdir()
    (ja_dir / "ui.json").write_text('{"ui.inventory.title": "持ち物"}', encoding="utf-8")
    (ja_dir / "items.json").write_text('{"item.key.name": "錆びた鍵"}', encoding="utf-8")

    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en")

    # Available languages check
    languages = loc.get_available_languages()
    lang_codes = [lang.code for lang in languages]
    assert "en" in lang_codes
    assert "de" in lang_codes
    assert "es" in lang_codes
    assert "ja" in lang_codes

    # Check EN translations
    loc.set_language(lang_code="en")
    assert loc.t(key="item.key.name") == "Rusty Key"
    assert loc.t(key="ui.inventory.title") == "Inventory"

    # Check DE translations
    loc.set_language(lang_code="de")
    assert loc.t(key="item.key.name") == "Rostiger Schlüssel"
    assert loc.t(key="ui.inventory.title") == "Inventar"

    # Check ES translations
    loc.set_language(lang_code="es")
    assert loc.t(key="item.key.name") == "Llave oxidada"
    assert loc.t(key="ui.inventory.title") == "Inventario"

    # Check JA translations
    loc.set_language(lang_code="ja")
    assert loc.t(key="item.key.name") == "錆びた鍵"
    assert loc.t(key="ui.inventory.title") == "持ち物"


@pytest.mark.feature("F-FW-I18N-002", hash="841cf")
@pytest.mark.constraint("F-FW-I18N-002-C-001", hash="a8ac4")
@pytest.mark.constraint("F-FW-I18N-002-C-002", hash="e5ebb")
@pytest.mark.constraint("F-FW-I18N-002-C-003", hash="3eb12")
def test_localization_manager_fallback(tmp_path: Path) -> None:
    """Test that missing keys fall back to default language or explicit default."""
    i18n_dir = tmp_path / "i18n"
    i18n_dir.mkdir()
    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "items.json").write_text('{"item.fallback": "Fallback Value"}', encoding="utf-8")

    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en")
    loc.set_language(lang_code="ja")

    # Key present in fallback
    assert loc.t(key="item.fallback") == "Fallback Value"

    # Non-existent key with default
    assert loc.t(key="non.existent.key", default="Custom Default") == "Custom Default"

    # Non-existent key without default returns the key itself
    assert loc.t(key="non.existent.key") == "non.existent.key"

    # Empty key returns empty string
    assert loc.t(key="") == ""


@pytest.mark.feature("F-FW-I18N-003", hash="2c2a2")
@pytest.mark.constraint("F-FW-I18N-003-C-001", hash="37394")
@pytest.mark.constraint("F-FW-I18N-003-C-002", hash="37cdb")
@pytest.mark.constraint("F-FW-I18N-003-C-003", hash="8c6bf")
def test_localization_manager_listener_callback(tmp_path: Path) -> None:
    """Test callback notification on language change."""
    i18n_dir = tmp_path / "i18n"
    i18n_dir.mkdir()

    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en")

    received_languages: list[str] = []

    def on_lang_change(code: str) -> None:
        received_languages.append(code)

    loc.add_language_changed_listener(listener=on_lang_change)
    loc.set_language(lang_code="de")
    loc.set_language(lang_code="es")
    loc.remove_language_changed_listener(listener=on_lang_change)
    loc.set_language(lang_code="ja")

    assert received_languages == ["de", "es"]


def test_localization_manager_loads_yaml_manifest_and_files(tmp_path: Path) -> None:
    """Test that LocalizationManager loads YAML manifest and resolves YAML translation strings."""
    i18n_dir = tmp_path / "i18n"
    i18n_dir.mkdir()

    manifest_yaml = """default_language: en
languages:
  - code: en
    name: English
    english_name: English
  - code: de
    name: Deutsch
    english_name: German
"""
    (i18n_dir / "i18n_manifest.yaml").write_text(manifest_yaml, encoding="utf-8")

    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "ui.yaml").write_text("ui:\n  inventory:\n    title: Inventory\n", encoding="utf-8")
    (en_dir / "items.yaml").write_text("item.key.name: Rusty Key\n", encoding="utf-8")

    de_dir = i18n_dir / "de"
    de_dir.mkdir()
    (de_dir / "ui.yaml").write_text("ui:\n  inventory:\n    title: Inventar\n", encoding="utf-8")
    (de_dir / "items.yaml").write_text("item.key.name: Rostiger Schlüssel\n", encoding="utf-8")

    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en")

    assert loc.default_language == "en"
    assert len(loc.get_available_languages()) == 2

    # Check EN
    loc.set_language(lang_code="en")
    assert loc.t(key="item.key.name") == "Rusty Key"
    assert loc.t(key="ui.inventory.title") == "Inventory"

    # Check DE
    loc.set_language(lang_code="de")
    assert loc.t(key="item.key.name") == "Rostiger Schlüssel"
    assert loc.t(key="ui.inventory.title") == "Inventar"


@pytest.mark.feature("F-FW-PROJECT-LAYOUT-005", hash="44c42")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-005-C-001", hash="a74e6")
def test_localization_manager_merges_distributed_scene_catalogs(tmp_path: Path) -> None:
    """Verify LocalizationManager merges global shared/i18n with scene-local bundle i18n catalogs."""
    assets = tmp_path / "assets"
    i18n_dir = assets / "shared" / "i18n"
    (i18n_dir / "en").mkdir(parents=True)
    (i18n_dir / "de").mkdir(parents=True)
    (i18n_dir / "i18n_manifest.yaml").write_text(
        "default_language: en\nlanguages:\n"
        "  - {code: en, name: English, english_name: English}\n"
        "  - {code: de, name: Deutsch, english_name: German}\n",
        encoding="utf-8",
    )
    (i18n_dir / "en" / "common.yaml").write_text("ui.menu.title: Menu\n", encoding="utf-8")
    (i18n_dir / "de" / "common.yaml").write_text("ui.menu.title: Menü\n", encoding="utf-8")

    scenes_dir = assets / "scenes"
    bundle = scenes_dir / "town" / "saloon_int"
    (bundle / "i18n").mkdir(parents=True)
    (bundle / "scene.yaml").write_text("id: saloon_int\n", encoding="utf-8")
    (bundle / "i18n" / "en.yaml").write_text("scene.saloon.title: The Saloon\n", encoding="utf-8")
    (bundle / "i18n" / "de.yaml").write_text("scene.saloon.title: Der Saloon\n", encoding="utf-8")

    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en", scenes_dir=scenes_dir)
    assert loc.t(key="ui.menu.title") == "Menu"
    assert loc.t(key="scene.saloon.title") == "The Saloon"

    loc.set_language(lang_code="de")
    assert loc.t(key="ui.menu.title") == "Menü"
    assert loc.t(key="scene.saloon.title") == "Der Saloon"
