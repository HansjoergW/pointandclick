"""Advisory content validation helpers emitting non-blocking PACContentAdvisoryWarning alerts."""

import json
import re
import warnings
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pacframework.core.json.loader import load_data_file
from pacframework.testing.validators_i18n import (
    _iter_language_files,
    _resolve_target_languages,
    collect_referenced_i18n_keys,
    flatten_translation_dict,
    load_language_keys,
)
from pacframework.testing.validators_story import _strip_ink_line_comment, collect_ink_source_files

_INK_DIVERT_PATTERN = re.compile(r"->\s*([A-Za-z_][A-Za-z0-9_]*)")
_INK_RESERVED_TARGETS = frozenset({"END", "DONE"})
_INK_ROOT_META_KEYS = frozenset({"global decl", "#f"})
_DEFAULT_IGNORED_COGNATES = frozenset({"OK", "Pause", "Audio", "Video", "Start", "Menu"})


class PACContentAdvisoryWarning(UserWarning):
    """Non-blocking advisory warning for PAC game content hygiene and maintainability."""


def _emit_advisories(*, category: str, findings: list[str]) -> list[str]:
    """Emit a PACContentAdvisoryWarning when findings are present and return the findings list."""
    if findings:
        msg = f"[{category}] {len(findings)} advisory finding(s):\n" + "\n".join(findings)
        warnings.warn(message=msg, category=PACContentAdvisoryWarning, stacklevel=3)
    return findings


def check_content_file_size_advisories(
    *,
    i18n_dir: Path | None = None,
    story_ink_path: Path | None = None,
    max_lines: int = 300,
) -> list[str]:
    """Check .ink and i18n catalog files for line counts exceeding the advisory modularity threshold.

    Args:
        i18n_dir: Optional localization root directory containing language catalogs.
        story_ink_path: Optional root .ink source file (resolved recursively across INCLUDEs).
        max_lines: Soft line-count threshold above which an advisory warning is emitted.

    Returns:
        List of advisory finding messages.
    """
    findings: list[str] = []

    if i18n_dir is not None and i18n_dir.is_dir():
        for ext in ("*.yaml", "*.yml", "*.json"):
            for file_path in sorted(i18n_dir.rglob(ext)):
                line_count = len(file_path.read_text(encoding="utf-8").splitlines())
                if line_count > max_lines:
                    rel = file_path.relative_to(i18n_dir)
                    findings.append(f"i18n file '{rel}' has {line_count} lines (threshold: {max_lines}).")

    if story_ink_path is not None and story_ink_path.is_file():
        for ink_file in collect_ink_source_files(root_ink_path=story_ink_path):
            line_count = len(ink_file.read_text(encoding="utf-8").splitlines())
            if line_count > max_lines:
                findings.append(f"Ink file '{ink_file.name}' has {line_count} lines (threshold: {max_lines}).")

    return _emit_advisories(category="CONTENT-SIZE", findings=findings)


def check_orphan_i18n_keys(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    scenes_dir: Path | None = None,
    items_path: Path | None = None,
    story_ink_path: Path | None = None,
    story_json_path: Path | None = None,
    ignored_prefixes: tuple[str, ...] = ("ui.",),
) -> list[str]:
    """Check for translation keys in the default catalog that are not referenced by game content.

    Args:
        i18n_dir: Localization root directory.
        default_language: Default canonical language code.
        scenes_dir: Optional scenes directory.
        items_path: Optional items catalog path.
        story_ink_path: Optional root .ink file path.
        story_json_path: Optional compiled main_story.json path.
        ignored_prefixes: Tuple of key prefixes excluded from orphan reporting (e.g. 'ui.').

    Returns:
        List of advisory finding messages for unreferenced i18n keys.
    """
    default_dir = i18n_dir / default_language
    if not default_dir.is_dir():
        return []

    default_keys = set(load_language_keys(lang_dir=default_dir, scenes_dir=scenes_dir).keys())
    referenced = set(
        collect_referenced_i18n_keys(
            scenes_dir=scenes_dir,
            items_path=items_path,
            story_ink_path=story_ink_path,
            story_json_path=story_json_path,
        ).keys()
    )

    orphans = [
        f"Unused i18n key '{key}' in default language '{default_language}'."
        for key in sorted(default_keys - referenced)
        if not key.startswith(ignored_prefixes)
    ]
    return _emit_advisories(category="I18N-ORPHAN", findings=orphans)


def _extract_knot_from_payload(*, payload: Any) -> str | None:
    """Extract an Ink knot name from an 'ink:<knot>' or 'ink_knot:<knot>' action payload."""
    if not isinstance(payload, str):
        return None
    if payload.startswith("ink:"):
        return payload.split(":", 1)[1].strip()
    if payload.startswith("ink_knot:"):
        return payload.split(":", 1)[1].strip()
    return None


def _collect_cutscene_knots(*, steps: list[Any], refs: set[str]) -> None:
    """Recursively collect Ink knot references from cutscene step lists."""
    for step in steps:
        if not isinstance(step, dict):
            continue
        if step.get("action") in ("parallel", "sequential") and isinstance(step.get("steps"), list):
            _collect_cutscene_knots(steps=step["steps"], refs=refs)
        elif step.get("action") == "start_dialog":
            knot = _extract_knot_from_payload(payload=step.get("dialog"))
            if knot:
                refs.add(knot)


def _collect_scene_knots(*, scenes_dir: Path) -> set[str]:
    """Collect all Ink knots referenced by hotspots, drawing hotspots, and cutscenes."""
    from pacframework.core.json.loader import SceneLoader

    refs: set[str] = set()
    for bundle in SceneLoader.discover_scene_bundles(scenes_path=scenes_dir):
        data = load_data_file(path=bundle.scene_file)
        if not isinstance(data, dict):
            continue
        _collect_scene_dict_knots(data=data, refs=refs)
    return refs


def _collect_hotspot_actions_knots(*, hotspot: Any, refs: set[str]) -> None:
    """Extract Ink knot references from a single hotspot dictionary's actions."""
    if not isinstance(hotspot, dict) or not isinstance(hotspot.get("actions"), dict):
        return
    for val in hotspot["actions"].values():
        knot = _extract_knot_from_payload(payload=val)
        if knot:
            refs.add(knot)


def _collect_scene_dict_knots(*, data: dict[str, Any], refs: set[str]) -> None:
    """Extract Ink knot references from a single parsed scene dictionary."""
    for hs in data.get("hotspots", []):
        _collect_hotspot_actions_knots(hotspot=hs, refs=refs)
    scenery = data.get("scenery")
    if isinstance(scenery, dict):
        for drawing in scenery.get("drawings", []):
            if isinstance(drawing, dict):
                _collect_hotspot_actions_knots(hotspot=drawing.get("hotspot"), refs=refs)
    cutscenes = data.get("cutscenes")
    if isinstance(cutscenes, dict):
        for cs_steps in cutscenes.values():
            if isinstance(cs_steps, list):
                _collect_cutscene_knots(steps=cs_steps, refs=refs)


def _collect_ink_internal_diverts(*, story_ink_path: Path) -> set[str]:
    """Collect knot names targeted by internal '-> knot' diverts across .ink sources."""
    targets: set[str] = set()
    for ink_file in collect_ink_source_files(root_ink_path=story_ink_path):
        for raw_line in ink_file.read_text(encoding="utf-8").splitlines():
            clean_line = _strip_ink_line_comment(line=raw_line)
            for target in _INK_DIVERT_PATTERN.findall(clean_line):
                if target not in _INK_RESERVED_TARGETS:
                    targets.add(target)
    return targets


def _collect_item_combination_knots(*, items_path: Path) -> set[str]:
    """Collect Ink knots referenced by item look_action and combination payloads in items.yaml/json."""
    try:
        data = load_data_file(path=items_path)
    except Exception:
        return set()

    if not isinstance(data, dict):
        return set()

    refs: set[str] = set()
    items = data.get("items", [])
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                knot = _extract_knot_from_payload(payload=item.get("look_action"))
                if knot:
                    refs.add(knot)

    combinations = data.get("combinations", [])
    if isinstance(combinations, list):
        for combo in combinations:
            if isinstance(combo, dict):
                knot = _extract_knot_from_payload(payload=combo.get("action"))
                if knot:
                    refs.add(knot)
    return refs


def check_unreferenced_ink_knots(
    *,
    story_json_path: Path,
    scenes_dir: Path | None = None,
    story_ink_path: Path | None = None,
    items_path: Path | None = None,
    extra_referenced_knots: set[str] | None = None,
    extra_payloads: Sequence[str | None] | None = None,
) -> list[str]:
    """Check for top-level Ink knots not referenced by scenes, items, config, or diverts.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Optional scenes directory.
        story_ink_path: Optional root .ink source file for internal divert detection.
        items_path: Optional path to items YAML/JSON database containing look_action and combinations.
        extra_referenced_knots: Optional additional referenced knot names (e.g. fallback payloads).
        extra_payloads: Optional sequence of additional action payloads (e.g. fallback_look_payload).

    Returns:
        List of advisory finding messages for unreferenced Ink knots.
    """
    if not story_json_path.is_file():
        return []

    story_data: dict[str, Any] = json.loads(story_json_path.read_text(encoding="utf-8"))
    root_elements: list[Any] = story_data.get("root", [])
    if len(root_elements) < 3 or not isinstance(root_elements[2], dict):
        return []

    declared_knots = {k for k in root_elements[2] if k not in _INK_ROOT_META_KEYS}
    referenced: set[str] = set(extra_referenced_knots or set())
    if extra_payloads is not None:
        for payload in extra_payloads:
            knot = _extract_knot_from_payload(payload=payload)
            if knot:
                referenced.add(knot)

    if scenes_dir is not None and scenes_dir.is_dir():
        referenced.update(_collect_scene_knots(scenes_dir=scenes_dir))
    if items_path is not None and items_path.is_file():
        referenced.update(_collect_item_combination_knots(items_path=items_path))
    if story_ink_path is not None and story_ink_path.is_file():
        referenced.update(_collect_ink_internal_diverts(story_ink_path=story_ink_path))

    findings = [
        f"Unreferenced Ink knot '{knot}' in '{story_json_path.name}'." for knot in sorted(declared_knots - referenced)
    ]
    return _emit_advisories(category="INK-UNREFERENCED-KNOT", findings=findings)


def check_i18n_key_namespace_alignment(*, i18n_dir: Path, default_language: str = "en") -> list[str]:
    """Check that keys inside dialogues/<scope>.yaml and scenes/<scope>.yaml match their file scope.

    Args:
        i18n_dir: Localization root directory.
        default_language: Default canonical language code.

    Returns:
        List of advisory finding messages for misaligned i18n keys.
    """
    default_dir = i18n_dir / default_language
    if not default_dir.is_dir():
        return []

    folder_prefix_map = {"dialogues": "dialogue", "scenes": "scene"}
    findings: list[str] = []

    for file_path in _iter_language_files(lang_dir=default_dir):
        rel = file_path.relative_to(default_dir)
        if len(rel.parts) < 2 or rel.parts[0] not in folder_prefix_map:
            continue
        expected_root = folder_prefix_map[rel.parts[0]]
        expected_scope = file_path.stem
        expected_prefix = f"{expected_root}.{expected_scope}."

        data = load_data_file(path=file_path)
        if not isinstance(data, dict):
            continue
        for key in sorted(flatten_translation_dict(data=data).keys()):
            if not key.startswith(expected_prefix):
                findings.append(f"Key '{key}' in '{rel}' does not match expected prefix '{expected_prefix}'.")

    return _emit_advisories(category="I18N-NAMESPACE", findings=findings)


def check_identical_to_default_translations(
    *,
    i18n_dir: Path,
    default_language: str = "en",
    min_length: int = 4,
    ignored_values: frozenset[str] = _DEFAULT_IGNORED_COGNATES,
) -> list[str]:
    """Check for target-language strings that are byte-identical to the default language.

    Args:
        i18n_dir: Localization root directory.
        default_language: Default canonical language code.
        min_length: Minimum stripped string length to flag (avoids short tokens like 'OK').
        ignored_values: Universal UI cognates excluded from identical-value advisories.

    Returns:
        List of advisory finding messages for potentially untranslated strings.
    """
    default_dir = i18n_dir / default_language
    if not default_dir.is_dir():
        return []

    default_map = load_language_keys(lang_dir=default_dir)
    findings: list[str] = []

    for lang in _resolve_target_languages(i18n_dir=i18n_dir, default_language=default_language):
        lang_dir = i18n_dir / lang
        if not lang_dir.is_dir():
            continue
        lang_map = load_language_keys(lang_dir=lang_dir)
        for key, default_val in sorted(default_map.items()):
            target_val = lang_map.get(key)
            stripped = default_val.strip()
            if (
                target_val is not None
                and target_val == default_val
                and len(stripped) >= min_length
                and stripped not in ignored_values
            ):
                findings.append(f"[{lang}] Key '{key}' is identical to default '{default_language}': {target_val!r}")

    return _emit_advisories(category="I18N-IDENTICAL", findings=findings)
