"""Validation helpers for internationalization (i18n) catalogs."""

import re
from pathlib import Path
from typing import Any

from pacframework.testing.validators_story import extract_ink_dialogue_keys

_PLACEHOLDER_PATTERN = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
_DOTTED_I18N_KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+$")
_NON_I18N_ACTION_PREFIXES = ("ink:", "ink_knot:", "cutscene:", "change_scene:")


def _iter_scene_i18n_files(*, scenes_dir: Path | None, lang_code: str) -> list[Path]:
    """Return sorted scene-local translation files at `<scene_bundle>/i18n/<lang>.{yaml,yml,json}`."""
    if scenes_dir is None or not scenes_dir.is_dir():
        return []
    from pacframework.core.json.loader import SceneLoader

    files: list[Path] = []
    for bundle in SceneLoader.discover_scene_bundles(scenes_path=scenes_dir):
        scene_i18n_dir = bundle.bundle_dir / "i18n"
        if not scene_i18n_dir.is_dir():
            continue
        for ext in ("yaml", "yml", "json"):
            candidate = scene_i18n_dir / f"{lang_code}.{ext}"
            if candidate.is_file():
                files.append(candidate)
    return files


def _iter_language_files(*, lang_dir: Path, scenes_dir: Path | None = None, lang_code: str | None = None) -> list[Path]:
    """Return sorted YAML/JSON catalog files under a language directory plus distributed scene catalogs."""
    file_paths: list[Path] = []
    if lang_dir.is_dir():
        for ext in ("*.yaml", "*.yml", "*.json"):
            file_paths.extend(lang_dir.rglob(ext))
    effective_lang = lang_code or lang_dir.name
    file_paths.extend(_iter_scene_i18n_files(scenes_dir=scenes_dir, lang_code=effective_lang))
    return sorted(file_paths)


def _flatten_raw_entries(*, data: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    """Recursively flatten nested translation dictionaries while preserving empty/None leaf values."""
    entries: dict[str, Any] = {}
    for k, v in data.items():
        full_k = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict):
            if "text" in v:
                entries[full_k] = v["text"]
            else:
                entries.update(_flatten_raw_entries(data=v, prefix=full_k))
        else:
            entries[full_k] = v
    return entries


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


def load_language_keys(*, lang_dir: Path, scenes_dir: Path | None = None) -> dict[str, str]:
    """Recursively collect all translation keys from global and optional scene-local catalogs.

    Args:
        lang_dir: Path to the language root directory.
        scenes_dir: Optional root scenes directory for distributed scene-local i18n catalogs.

    Returns:
        Dictionary mapping all collected keys to translation values.
    """
    keys: dict[str, str] = {}
    if not lang_dir.is_dir() and scenes_dir is None:
        return keys

    from pacframework.core.json.loader import load_data_file

    for file_path in _iter_language_files(lang_dir=lang_dir, scenes_dir=scenes_dir, lang_code=lang_dir.name):
        try:
            data = load_data_file(path=file_path)
            if isinstance(data, dict):
                keys.update(flatten_translation_dict(data=data))
        except Exception:
            continue
    return keys


def _resolve_target_languages(*, i18n_dir: Path, default_language: str) -> list[str]:
    """Extract list of target languages from manifest (YAML or JSON) or directory scanning."""
    from pacframework.core.json.loader import load_data_file

    manifest_data: dict[str, Any] | None = None
    for candidate in ("i18n_manifest.yaml", "i18n_manifest.yml", "i18n_manifest.json"):
        manifest_path = i18n_dir / candidate
        if manifest_path.is_file():
            manifest_data = load_data_file(path=manifest_path)
            break

    if manifest_data:
        languages: list[str] = []
        for lang_entry in manifest_data.get("languages", []):
            code = lang_entry.get("code")
            if code and code != default_language:
                languages.append(code)
        return languages

    return [
        d.name for d in i18n_dir.iterdir() if d.is_dir() and d.name != default_language and not d.name.startswith(".")
    ]


def validate_i18n_parity(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    scenes_dir: Path | None = None,
) -> None:
    """Verify that all target language directories contain 100% key parity with the default language.

    Args:
        i18n_dir: Directory containing translation catalogs.
        default_language: The default canonical language code (e.g. 'en').
        scenes_dir: Optional root scenes directory for distributed scene-local i18n catalogs.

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

    default_keys = set(load_language_keys(lang_dir=default_dir, scenes_dir=scenes_dir).keys())
    if not default_keys:
        msg = f"Default language '{default_language}' translation catalogue is empty in {default_dir}"
        raise ValueError(msg)

    target_languages = _resolve_target_languages(i18n_dir=i18n_dir, default_language=default_language)

    for lang in target_languages:
        lang_dir = i18n_dir / lang
        if not lang_dir.is_dir():
            msg = f"Target language directory missing: {lang_dir}"
            raise FileNotFoundError(msg)

        lang_keys = set(load_language_keys(lang_dir=lang_dir, scenes_dir=scenes_dir).keys())
        missing = default_keys - lang_keys
        extra = lang_keys - default_keys

        if missing:
            msg = f"Language '{lang}' is missing keys: {sorted(missing)}"
            raise AssertionError(msg)
        if extra:
            msg = f"Language '{lang}' has extra keys not in default '{default_language}': {sorted(extra)}"
            raise AssertionError(msg)


def validate_i18n_no_duplicate_keys(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    scenes_dir: Path | None = None,
) -> None:
    """Verify that no translation key is defined in multiple files within the same language.

    Args:
        i18n_dir: Directory containing translation catalogs.
        default_language: The default canonical language code (e.g. 'en').
        scenes_dir: Optional root scenes directory for distributed scene-local i18n catalogs.

    Raises:
        FileNotFoundError: If i18n_dir or any language directory is missing.
        AssertionError: If duplicate keys are detected across catalog files in a language.
    """
    if not i18n_dir.is_dir():
        msg = f"Localization directory not found: {i18n_dir}"
        raise FileNotFoundError(msg)

    from pacframework.core.json.loader import load_data_file

    languages = [default_language, *_resolve_target_languages(i18n_dir=i18n_dir, default_language=default_language)]
    duplicates: list[str] = []

    for lang in languages:
        lang_dir = i18n_dir / lang
        if not lang_dir.is_dir():
            msg = f"Language directory not found: {lang_dir}"
            raise FileNotFoundError(msg)

        seen: dict[str, str] = {}
        for file_path in _iter_language_files(lang_dir=lang_dir, scenes_dir=scenes_dir, lang_code=lang):
            data = load_data_file(path=file_path)
            if not isinstance(data, dict):
                continue
            for key in sorted(_flatten_raw_entries(data=data).keys()):
                label = str(file_path.relative_to(lang_dir)) if lang_dir in file_path.parents else str(file_path)
                if key in seen:
                    duplicates.append(f"[{lang}] Duplicate key '{key}' in {label} (first defined in {seen[key]})")
                else:
                    seen[key] = label

    if duplicates:
        msg = "Duplicate i18n keys detected across catalog files:\n" + "\n".join(duplicates)
        raise AssertionError(msg)


def _load_raw_language_entries(*, lang_dir: Path, scenes_dir: Path | None = None) -> dict[str, Any]:
    """Load and merge raw flattened entries from global and optional scene-local catalog files."""
    from pacframework.core.json.loader import load_data_file

    merged: dict[str, Any] = {}
    for file_path in _iter_language_files(lang_dir=lang_dir, scenes_dir=scenes_dir, lang_code=lang_dir.name):
        data = load_data_file(path=file_path)
        if isinstance(data, dict):
            merged.update(_flatten_raw_entries(data=data))
    return merged


def _check_placeholder_parity(
    *,
    lang: str,
    default_entries: dict[str, Any],
    lang_entries: dict[str, Any],
) -> list[str]:
    """Return formatted errors for placeholder mismatches between default and target language."""
    errors: list[str] = []
    for key, default_val in sorted(default_entries.items()):
        if not isinstance(default_val, str) or key not in lang_entries:
            continue
        target_val = lang_entries[key]
        if not isinstance(target_val, str):
            continue
        expected_ph = set(_PLACEHOLDER_PATTERN.findall(default_val))
        actual_ph = set(_PLACEHOLDER_PATTERN.findall(target_val))
        if expected_ph != actual_ph:
            errors.append(
                f"[{lang}] Key '{key}' placeholder mismatch: expected {sorted(expected_ph)}, got {sorted(actual_ph)}"
            )
    return errors


def validate_i18n_values_and_placeholders(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    scenes_dir: Path | None = None,
) -> None:
    """Verify that all translation values are non-empty strings with matching {placeholder} tokens.

    Args:
        i18n_dir: Directory containing translation catalogs.
        default_language: The default canonical language code (e.g. 'en').
        scenes_dir: Optional root scenes directory for distributed scene-local i18n catalogs.

    Raises:
        FileNotFoundError: If i18n_dir or any language directory is missing.
        AssertionError: If any translation value is empty/None or has mismatched placeholders.
    """
    if not i18n_dir.is_dir():
        msg = f"Localization directory not found: {i18n_dir}"
        raise FileNotFoundError(msg)

    languages = [default_language, *_resolve_target_languages(i18n_dir=i18n_dir, default_language=default_language)]
    raw_by_lang: dict[str, dict[str, Any]] = {}
    errors: list[str] = []

    for lang in languages:
        lang_dir = i18n_dir / lang
        if not lang_dir.is_dir():
            msg = f"Language directory not found: {lang_dir}"
            raise FileNotFoundError(msg)
        merged = _load_raw_language_entries(lang_dir=lang_dir, scenes_dir=scenes_dir)
        raw_by_lang[lang] = merged

        for key, val in sorted(merged.items()):
            if not isinstance(val, str) or not val.strip():
                errors.append(f"[{lang}] Key '{key}' has empty or non-string value: {val!r}")

    default_entries = raw_by_lang.get(default_language, {})
    for lang in languages[1:]:
        errors.extend(
            _check_placeholder_parity(lang=lang, default_entries=default_entries, lang_entries=raw_by_lang[lang])
        )

    if errors:
        msg = "Invalid i18n values or placeholder mismatches:\n" + "\n".join(errors)
        raise AssertionError(msg)


def _record_ref(*, refs: dict[str, set[str]], key: str, source: str) -> None:
    """Record a referenced i18n key and its source label."""
    refs.setdefault(key, set()).add(source)


def _collect_cutscene_dialog_refs(*, steps: list[Any], source: str, refs: dict[str, set[str]]) -> None:
    """Recursively collect non-ink i18n dialog keys from cutscene step lists."""
    for step in steps:
        if not isinstance(step, dict):
            continue
        if step.get("action") in ("parallel", "sequential") and isinstance(step.get("steps"), list):
            _collect_cutscene_dialog_refs(steps=step["steps"], source=source, refs=refs)
        elif step.get("action") == "start_dialog":
            dialog = step.get("dialog")
            if (
                isinstance(dialog, str)
                and not dialog.startswith(_NON_I18N_ACTION_PREFIXES)
                and _DOTTED_I18N_KEY_PATTERN.match(dialog)
            ):
                _record_ref(refs=refs, key=dialog, source=source)


def _collect_hotspot_refs(*, hotspot: dict[str, Any], source: str, refs: dict[str, set[str]]) -> None:
    """Collect i18n keys referenced by a hotspot definition."""
    name = hotspot.get("name")
    if isinstance(name, str) and name.strip():
        _record_ref(refs=refs, key=name, source=f"{source}.name")
    actions = hotspot.get("actions")
    if isinstance(actions, dict):
        look = actions.get("look")
        if isinstance(look, str) and look.strip() and not look.startswith(_NON_I18N_ACTION_PREFIXES):
            _record_ref(refs=refs, key=look, source=f"{source}.actions.look")


def _collect_scene_file_refs(*, scene_file: Path, refs: dict[str, set[str]]) -> None:
    """Collect all i18n key references from a single scene file."""
    from pacframework.core.json.loader import load_data_file

    data = load_data_file(path=scene_file)
    if not isinstance(data, dict):
        return
    for hs in data.get("hotspots", []):
        if isinstance(hs, dict):
            _collect_hotspot_refs(hotspot=hs, source=f"{scene_file.name}:hotspot:{hs.get('id', 'hotspot')}", refs=refs)
    scenery = data.get("scenery")
    if isinstance(scenery, dict):
        for drawing in scenery.get("drawings", []):
            if isinstance(drawing, dict) and isinstance(drawing.get("hotspot"), dict):
                _collect_hotspot_refs(
                    hotspot=drawing["hotspot"],
                    source=f"{scene_file.name}:drawing:{drawing.get('id', 'drawing')}",
                    refs=refs,
                )
    cutscenes = data.get("cutscenes")
    if isinstance(cutscenes, dict):
        for cs_id, cs_steps in cutscenes.items():
            if isinstance(cs_steps, list):
                _collect_cutscene_dialog_refs(steps=cs_steps, source=f"{scene_file.name}:cutscene:{cs_id}", refs=refs)


def _collect_items_file_refs(*, items_path: Path, refs: dict[str, set[str]]) -> None:
    """Collect all i18n key references from an items database file."""
    from pacframework.core.json.loader import load_data_file

    items_data = load_data_file(path=items_path)
    if not isinstance(items_data, dict):
        return
    for item in items_data.get("items", []):
        if not isinstance(item, dict):
            continue
        item_id = item.get("id", "item")
        for field in ("name", "description"):
            val = item.get(field)
            if isinstance(val, str) and val.strip():
                _record_ref(refs=refs, key=val, source=f"{items_path.name}:{item_id}.{field}")


def collect_referenced_i18n_keys(
    *,
    scenes_dir: Path | None = None,
    items_path: Path | None = None,
    story_ink_path: Path | None = None,
    story_json_path: Path | None = None,
) -> dict[str, set[str]]:
    """Collect all i18n keys referenced across scenes, items, and Ink stories.

    Args:
        scenes_dir: Optional directory containing scene YAML/JSON definitions.
        items_path: Optional path to items.yaml/json.
        story_ink_path: Optional path to root .ink file.
        story_json_path: Optional path to compiled main_story.json.

    Returns:
        Mapping of referenced i18n key to set of source labels.
    """
    refs: dict[str, set[str]] = {}

    if scenes_dir is not None and scenes_dir.is_dir():
        from pacframework.core.json.loader import SceneLoader

        for bundle in SceneLoader.discover_scene_bundles(scenes_path=scenes_dir):
            _collect_scene_file_refs(scene_file=bundle.scene_file, refs=refs)

    if items_path is not None and items_path.is_file():
        _collect_items_file_refs(items_path=items_path, refs=refs)

    for ink_key in sorted(extract_ink_dialogue_keys(story_ink_path=story_ink_path, story_json_path=story_json_path)):
        _record_ref(refs=refs, key=ink_key, source="ink_story")

    return refs


def validate_i18n_key_references(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    scenes_dir: Path | None = None,
    items_path: Path | None = None,
    story_ink_path: Path | None = None,
    story_json_path: Path | None = None,
) -> None:
    """Verify that all i18n keys referenced in scenes, items, and Ink exist in the default catalog.

    Args:
        i18n_dir: Directory containing translation catalogs.
        default_language: The default canonical language code (e.g. 'en').
        scenes_dir: Optional directory containing scene YAML/JSON definitions.
        items_path: Optional path to items.yaml/json.
        story_ink_path: Optional path to root .ink file.
        story_json_path: Optional path to compiled main_story.json.

    Raises:
        FileNotFoundError: If i18n_dir or the default language directory is missing.
        AssertionError: If any referenced i18n key is missing from the default catalog.
    """
    if not i18n_dir.is_dir():
        msg = f"Localization directory not found: {i18n_dir}"
        raise FileNotFoundError(msg)
    default_dir = i18n_dir / default_language
    if not default_dir.is_dir():
        msg = f"Default translation directory not found: {default_dir}"
        raise FileNotFoundError(msg)

    default_keys = set(load_language_keys(lang_dir=default_dir, scenes_dir=scenes_dir).keys())
    referenced = collect_referenced_i18n_keys(
        scenes_dir=scenes_dir,
        items_path=items_path,
        story_ink_path=story_ink_path,
        story_json_path=story_json_path,
    )

    missing = [
        f"'{key}' (referenced in {', '.join(sorted(sources))})"
        for key, sources in sorted(referenced.items())
        if key not in default_keys
    ]
    if missing:
        msg = f"Referenced i18n keys missing from default language '{default_language}':\n" + "\n".join(missing)
        raise AssertionError(msg)
