"""Reusable testing utilities, validators, and test helpers for point-and-click adventure games."""

import json
from pathlib import Path
from typing import Any

from bink.story import Story


def flatten_translation_dict(*, data: dict[str, Any], prefix: str = "") -> dict[str, str]:
    """Recursively flatten nested translation dictionaries to dot-separated key pairs.

    Args:
        data: Nested translation dictionary.
        prefix: Current dot-separated key prefix.

    Returns:
        Flattened dictionary mapping dotted keys to localized strings.
    """
    keys: dict[str, str] = {}
    for k, v in data.items():
        full_k = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            if "text" in v and isinstance(v["text"], str):
                keys[full_k] = v["text"]
            else:
                keys.update(flatten_translation_dict(data=v, prefix=full_k))
        elif isinstance(v, str):
            keys[full_k] = v
    return keys


def load_language_keys(*, lang_dir: Path) -> dict[str, str]:
    """Recursively collect all translation keys from JSON files in a language directory.

    Args:
        lang_dir: Path to the language root directory.

    Returns:
        Dictionary mapping all collected keys to translation values.
    """
    keys: dict[str, str] = {}
    if not lang_dir.is_dir():
        return keys

    for json_file in lang_dir.rglob("*.json"):
        with json_file.open(encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                keys.update(flatten_translation_dict(data=data))
    return keys


def validate_i18n_parity(*, i18n_dir: Path, default_language: str = "en") -> None:
    """Verify that all target language directories contain 100% key parity with the default language.

    Args:
        i18n_dir: Directory containing translation catalogs.
        default_language: The default canonical language code (e.g. 'en').

    Raises:
        FileNotFoundError: If the i18n directory or language directories are missing.
        ValueError: If the default translation catalogue is empty.
        AssertionError: If key parity is violated across languages.
    """
    if not i18n_dir.is_dir():
        msg = f"Localization directory not found: {i18n_dir}"
        raise FileNotFoundError(msg)

    default_dir = i18n_dir / default_language
    if not default_dir.is_dir():
        msg = f"Default translation directory not found: {default_dir}"
        raise FileNotFoundError(msg)

    default_keys = set(load_language_keys(lang_dir=default_dir).keys())
    if not default_keys:
        msg = f"Default language '{default_language}' translation catalogue is empty in {default_dir}"
        raise ValueError(msg)

    # Check against manifest if available, or all subdirectories
    manifest_path = i18n_dir / "i18n_manifest.json"
    target_languages: list[str] = []
    if manifest_path.is_file():
        with manifest_path.open(encoding="utf-8") as f:
            manifest_data = json.load(f)
        for lang_entry in manifest_data.get("languages", []):
            code = lang_entry.get("code")
            if code and code != default_language:
                target_languages.append(code)
    else:
        target_languages = [
            d.name
            for d in i18n_dir.iterdir()
            if d.is_dir() and d.name != default_language and not d.name.startswith(".")
        ]

    for lang in target_languages:
        lang_dir = i18n_dir / lang
        if not lang_dir.is_dir():
            msg = f"Target language directory missing: {lang_dir}"
            raise FileNotFoundError(msg)

        lang_keys = set(load_language_keys(lang_dir=lang_dir).keys())
        missing = default_keys - lang_keys
        extra = lang_keys - default_keys

        if missing:
            msg = f"Language '{lang}' is missing keys: {sorted(missing)}"
            raise AssertionError(msg)
        if extra:
            msg = f"Language '{lang}' has extra keys not in default '{default_language}': {sorted(extra)}"
            raise AssertionError(msg)


def validate_asset_catalog(*, assets_json_path: Path, schema_path: Path | None = None) -> None:
    """Validate an assets.json database against the asset catalog Pydantic model.

    Args:
        assets_json_path: Path to assets.json.
        schema_path: Optional path to asset.schema.json (deprecated, kept for compatibility).

    Raises:
        FileNotFoundError: If the asset database file does not exist (or provided schema_path does not exist).
        pydantic.ValidationError: If the assets.json file fails Pydantic schema validation.
    """
    if schema_path is not None and not schema_path.is_file():
        msg = f"Asset schema not found at: {schema_path}"
        raise FileNotFoundError(msg)
    if not assets_json_path.is_file():
        msg = f"Asset database not found at: {assets_json_path}"
        raise FileNotFoundError(msg)

    with assets_json_path.open(encoding="utf-8") as f:
        assets_data = json.load(f)

    from pacframework.core.assets.models import AssetCatalogModel

    AssetCatalogModel.model_validate(assets_data)


def _extract_knots_from_file(*, json_file: Path, referenced_knots: set[str]) -> None:
    try:
        with json_file.open(encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return

    if not isinstance(data, dict):
        return

    for hotspot in data.get("hotspots", []):
        for action_val in hotspot.get("actions", {}).values():
            if isinstance(action_val, str) and action_val.startswith("ink_knot:"):
                referenced_knots.add(action_val.split(":", 1)[1])


def validate_ink_knots(*, story_json_path: Path, scenes_dir: Path) -> None:
    """Validate that all Ink knots referenced in scene JSON files exist in the compiled story.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Directory containing scene JSON definitions.

    Raises:
        FileNotFoundError: If the compiled story file or scenes directory is missing.
        AssertionError: If a referenced knot is missing from the compiled story.
    """
    if not story_json_path.is_file():
        msg = f"Compiled story JSON not found at {story_json_path}"
        raise FileNotFoundError(msg)
    if not scenes_dir.is_dir():
        msg = f"Scenes directory not found at {scenes_dir}"
        raise FileNotFoundError(msg)

    referenced_knots: set[str] = set()
    for json_file in scenes_dir.glob("*.json"):
        _extract_knots_from_file(json_file=json_file, referenced_knots=referenced_knots)

    story_content = story_json_path.read_text(encoding="utf-8")
    story = Story(story_content)

    for knot in referenced_knots:
        try:
            story.choose_path_string(knot)
        except Exception as e:
            msg = f"Referenced Ink knot '{knot}' does not exist in story: {e}"
            raise AssertionError(msg) from e
