"""Validation helpers for Ink narrative story knots and visible_if variables referenced across scenes."""

import json
import re
from pathlib import Path
from typing import Any

from bink.story import Story

from pacframework.core.json.loader import load_data_file

_CONDITION_IDENT_PATTERN = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
_CONDITION_KEYWORDS = frozenset({"and", "or", "not", "true", "false"})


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


def validate_ink_knots(*, story_json_path: Path, scenes_dir: Path) -> None:
    """Validate that all Ink knots referenced in scene definitions exist in the compiled story.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Directory containing scene YAML/JSON definitions.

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
    for ext in ("*.yaml", "*.yml", "*.json"):
        for scene_file in sorted(scenes_dir.glob(ext)):
            _extract_knots_from_file(file_path=scene_file, referenced_knots=referenced_knots)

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

    declared_vars = _extract_declared_ink_vars(story_json_path=story_json_path)
    unknown_refs: list[str] = []

    for ext in ("*.yaml", "*.yml", "*.json"):
        for scene_file in sorted(scenes_dir.glob(ext)):
            unknown_refs.extend(_find_unknown_vars_in_file(scene_file=scene_file, declared_vars=declared_vars))

    if unknown_refs:
        msg = "Scene visible_if references undeclared Ink variables:\n" + "\n".join(unknown_refs)
        raise AssertionError(msg)
