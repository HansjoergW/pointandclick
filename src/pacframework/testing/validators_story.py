"""Validation helpers for Ink narrative story knots and visible_if variables referenced across scenes."""

import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bink.story import Story

from pacframework.core.json.loader import load_data_file

_CONDITION_IDENT_PATTERN = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
_CONDITION_KEYWORDS = frozenset({"and", "or", "not", "true", "false"})
_INK_INCLUDE_PATTERN = re.compile(r"^\s*INCLUDE\s+(.+?)\s*$")
_INK_DIALOGUE_KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+$")


def _strip_ink_line_comment(*, line: str) -> str:
    """Remove trailing // comments from an Ink source line."""
    idx = line.find("//")
    return line[:idx] if idx != -1 else line


def collect_ink_source_files(*, root_ink_path: Path) -> list[Path]:
    """Recursively collect an Ink entry file and all INCLUDEd .ink source files.

    Args:
        root_ink_path: Path to the root .ink story file (e.g., main_story.ink).

    Returns:
        Deterministic list of resolved .ink file paths in DFS include order.

    Raises:
        FileNotFoundError: If root_ink_path or any INCLUDEd .ink file does not exist.
    """
    if not root_ink_path.is_file():
        msg = f"Ink source file not found at {root_ink_path}"
        raise FileNotFoundError(msg)

    collected: list[Path] = []
    visited: set[Path] = set()

    def _walk(*, current: Path) -> None:
        resolved = current.resolve()
        if resolved in visited:
            return
        if not resolved.is_file():
            msg = f"Included Ink source file not found at {current}"
            raise FileNotFoundError(msg)
        visited.add(resolved)
        collected.append(resolved)

        for raw_line in resolved.read_text(encoding="utf-8").splitlines():
            clean_line = _strip_ink_line_comment(line=raw_line).strip()
            match = _INK_INCLUDE_PATTERN.match(clean_line)
            if match:
                include_rel = match.group(1).strip().strip('"').strip("'")
                _walk(current=resolved.parent / include_rel)

    _walk(current=root_ink_path)
    return collected


def validate_ink_story_freshness(
    *,
    story_json_path: Path,
    root_ink_path: Path | None = None,
    mtime_tolerance_seconds: float = 2.0,
) -> None:
    """Verify that the compiled Ink JSON story is not older than its .ink source files.

    Args:
        story_json_path: Path to compiled main_story.json.
        root_ink_path: Optional explicit path to root .ink file; defaults to story_json_path with .ink suffix.
        mtime_tolerance_seconds: Grace window in seconds to tolerate sub-second git checkout/merge mtime ties
            (default: 2.0).

    Raises:
        FileNotFoundError: If story_json_path (or an explicitly provided root_ink_path / INCLUDE) is missing.
        AssertionError: If any .ink source file has a modification time newer than story_json_path plus tolerance.
    """
    if not story_json_path.is_file():
        msg = f"Compiled story JSON not found at {story_json_path}"
        raise FileNotFoundError(msg)

    if root_ink_path is None:
        inferred = story_json_path.with_suffix(".ink")
        if not inferred.is_file():
            return
        ink_entry = inferred
    else:
        ink_entry = root_ink_path

    source_files = collect_ink_source_files(root_ink_path=ink_entry)
    json_mtime = story_json_path.stat().st_mtime
    stale_sources = [src for src in source_files if src.stat().st_mtime > json_mtime + mtime_tolerance_seconds]

    if stale_sources:
        stale_names = ", ".join(str(p.name) for p in stale_sources)
        msg = (
            f"Compiled Ink story '{story_json_path.name}' is older than .ink source file(s): "
            f"{stale_names}. Recompile with inklecate."
        )
        raise AssertionError(msg)


def _walk_json_strings(*, node: Any, keys: set[str]) -> None:
    """Recursively extract dotted dialogue keys from compiled Ink JSON string nodes."""
    if isinstance(node, str):
        if node.startswith("^"):
            candidate = node[1:].strip()
            if _INK_DIALOGUE_KEY_PATTERN.match(candidate):
                keys.add(candidate)
    elif isinstance(node, list):
        for item in node:
            _walk_json_strings(node=item, keys=keys)
    elif isinstance(node, dict):
        for val in node.values():
            _walk_json_strings(node=val, keys=keys)


def extract_ink_dialogue_keys(
    *,
    story_ink_path: Path | None = None,
    story_json_path: Path | None = None,
) -> set[str]:
    """Extract dotted i18n dialogue keys emitted by an Ink story.

    Prefers parsing the .ink source graph (including INCLUDEd files) when available,
    falling back to compiled Ink JSON string nodes.

    Args:
        story_ink_path: Optional path to root .ink file.
        story_json_path: Optional path to compiled main_story.json.

    Returns:
        Set of dotted i18n keys emitted by the Ink story.
    """
    keys: set[str] = set()
    if story_ink_path is not None and story_ink_path.is_file():
        for src in collect_ink_source_files(root_ink_path=story_ink_path):
            for raw_line in src.read_text(encoding="utf-8").splitlines():
                clean = _strip_ink_line_comment(line=raw_line).strip()
                if not clean or clean[0] in ("=", "~", "#", "-", "{", "}", "/"):
                    continue
                if clean.startswith(("VAR ", "INCLUDE ", "->")):
                    continue
                if _INK_DIALOGUE_KEY_PATTERN.match(clean):
                    keys.add(clean)
        return keys

    if story_json_path is not None and story_json_path.is_file():
        story_data = json.loads(story_json_path.read_text(encoding="utf-8"))
        _walk_json_strings(node=story_data, keys=keys)
    return keys


def _extract_knots_from_file(*, file_path: Path, referenced_knots: set[str]) -> None:
    """Extract all ink_knot action references from a scene file into referenced_knots set."""
    try:
        data = load_data_file(path=file_path)
    except Exception:
        return

    if not isinstance(data, dict):
        return

    for hotspot in data.get("hotspots", []):
        for action_val in hotspot.get("actions", {}).values():
            if isinstance(action_val, str) and action_val.startswith("ink_knot:"):
                referenced_knots.add(action_val.split(":", 1)[1])


def _add_knot_from_payload(*, payload: Any, referenced_knots: set[str]) -> None:
    """Extract and record an Ink knot name from an 'ink:' or 'ink_knot:' payload string."""
    if isinstance(payload, str) and payload.startswith(("ink:", "ink_knot:")):
        knot = payload.split(":", 1)[1].strip()
        if knot:
            referenced_knots.add(knot)


def _extract_knots_from_items_file(*, items_file: Path, referenced_knots: set[str]) -> None:
    """Extract all ink:/ink_knot: action references from item look_action and combinations."""
    try:
        data = load_data_file(path=items_file)
    except Exception:
        return

    if not isinstance(data, dict):
        return

    for item in data.get("items", []) if isinstance(data.get("items"), list) else []:
        if isinstance(item, dict):
            _add_knot_from_payload(payload=item.get("look_action"), referenced_knots=referenced_knots)

    for combo in data.get("combinations", []) if isinstance(data.get("combinations"), list) else []:
        if isinstance(combo, dict):
            _add_knot_from_payload(payload=combo.get("action"), referenced_knots=referenced_knots)


def validate_ink_knots(
    *,
    story_json_path: Path,
    scenes_dir: Path,
    items_file: Path | None = None,
    extra_payloads: Sequence[str | None] | None = None,
) -> None:
    """Validate that all Ink knots referenced in scenes, items, and config payloads exist in the compiled story.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Directory containing scene YAML/JSON definitions.
        items_file: Optional path to items YAML/JSON database containing look_action and combination recipes.
        extra_payloads: Optional sequence of additional action payloads (e.g. fallback_look_payload).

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

    from pacframework.core.json.loader import SceneLoader

    referenced_knots: set[str] = set()
    for bundle in SceneLoader.discover_scene_bundles(scenes_path=scenes_dir):
        _extract_knots_from_file(file_path=bundle.scene_file, referenced_knots=referenced_knots)

    if items_file is not None and items_file.is_file():
        _extract_knots_from_items_file(items_file=items_file, referenced_knots=referenced_knots)

    if extra_payloads is not None:
        for payload in extra_payloads:
            if isinstance(payload, str) and payload.startswith(("ink:", "ink_knot:")):
                knot = payload.split(":", 1)[1].strip()
                if knot:
                    referenced_knots.add(knot)

    story_content = story_json_path.read_text(encoding="utf-8")
    story = Story(story_content)

    for knot in sorted(referenced_knots):
        try:
            story.choose_path_string(knot)
        except Exception as e:
            msg = f"Referenced Ink knot '{knot}' does not exist in story: {e}"
            raise AssertionError(msg) from e


def _extract_declared_ink_vars(*, story_json_path: Path) -> set[str]:
    """Extract global VAR declarations from a compiled Ink story JSON file."""
    story_data: dict[str, Any] = json.loads(story_json_path.read_text(encoding="utf-8"))
    root_elements: list[Any] = story_data.get("root", [])
    if len(root_elements) < 3 or not isinstance(root_elements[2], dict):
        return set()
    global_decl: list[Any] = root_elements[2].get("global decl", [])
    return {str(item["VAR="]) for item in global_decl if isinstance(item, dict) and "VAR=" in item}


def _collect_scenery_visible_if(*, scenery: dict[str, Any]) -> list[tuple[str, str]]:
    """Collect (source_label, visible_if_expr) tuples from scenery drawings and parallax layers."""
    entries: list[tuple[str, str]] = []
    for drawing in scenery.get("drawings", []):
        if not isinstance(drawing, dict):
            continue
        drawing_id = str(drawing.get("id", "drawing"))
        vis = drawing.get("visible_if")
        if isinstance(vis, str) and vis.strip():
            entries.append((f"drawing:{drawing_id}", vis))
        embedded_hs = drawing.get("hotspot")
        if isinstance(embedded_hs, dict):
            hs_vis = embedded_hs.get("visible_if")
            if isinstance(hs_vis, str) and hs_vis.strip():
                entries.append((f"drawing_hotspot:{drawing_id}", hs_vis))
    for layer in scenery.get("parallax_layers", []):
        if isinstance(layer, dict):
            layer_vis = layer.get("visible_if")
            if isinstance(layer_vis, str) and layer_vis.strip():
                entries.append((f"parallax:{layer.get('id', 'layer')}", layer_vis))
    return entries


def _collect_visible_if_entries(*, data: dict[str, Any]) -> list[tuple[str, str]]:
    """Collect (source_label, visible_if_expr) tuples from a parsed scene dictionary."""
    entries: list[tuple[str, str]] = []
    scenery = data.get("scenery")
    if isinstance(scenery, dict):
        entries.extend(_collect_scenery_visible_if(scenery=scenery))
    for hotspot in data.get("hotspots", []):
        if isinstance(hotspot, dict):
            hs_vis = hotspot.get("visible_if")
            if isinstance(hs_vis, str) and hs_vis.strip():
                entries.append((f"hotspot:{hotspot.get('id', 'hotspot')}", hs_vis))
    return entries


def _find_unknown_vars_in_file(*, scene_file: Path, declared_vars: set[str]) -> list[str]:
    """Return formatted error strings for any undeclared visible_if variables in a single scene file."""
    try:
        data = load_data_file(path=scene_file)
    except Exception:
        return []
    if not isinstance(data, dict):
        return []

    unknown: list[str] = []
    for source_label, expr in _collect_visible_if_entries(data=data):
        for ident in _CONDITION_IDENT_PATTERN.findall(expr):
            if ident.lower() not in _CONDITION_KEYWORDS and ident not in declared_vars:
                unknown.append(f"{scene_file.name} ({source_label}): '{ident}' in visible_if='{expr}'")
    return unknown


def validate_scene_visible_if_variables(*, story_json_path: Path, scenes_dir: Path) -> None:
    """Validate that all variables referenced in scene visible_if expressions exist in the compiled Ink story.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Directory containing scene YAML/JSON definitions.

    Raises:
        FileNotFoundError: If the compiled story file or scenes directory is missing.
        AssertionError: If any visible_if expression references an undeclared Ink variable.
    """
    if not story_json_path.is_file():
        msg = f"Compiled story JSON not found at {story_json_path}"
        raise FileNotFoundError(msg)
    if not scenes_dir.is_dir():
        msg = f"Scenes directory not found at {scenes_dir}"
        raise FileNotFoundError(msg)

    from pacframework.core.json.loader import SceneLoader

    declared_vars = _extract_declared_ink_vars(story_json_path=story_json_path)
    unknown_refs: list[str] = []

    for bundle in SceneLoader.discover_scene_bundles(scenes_path=scenes_dir):
        unknown_refs.extend(_find_unknown_vars_in_file(scene_file=bundle.scene_file, declared_vars=declared_vars))

    if unknown_refs:
        msg = "Scene visible_if references undeclared Ink variables:\n" + "\n".join(unknown_refs)
        raise AssertionError(msg)
