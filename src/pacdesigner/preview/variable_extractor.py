"""Helper extracting Ink story variables and item catalog for preview configuration."""

import json
import logging
from pathlib import Path
from typing import Any

from pacframework.core.scene.models import SceneModel

logger = logging.getLogger(__name__)


def extract_story_variables(
    *,
    story_file: Path | None = None,
    scene_model: SceneModel | None = None,
) -> dict[str, Any]:
    """Extract known global story variables and scene-referenced state flags.

    Args:
        story_file: Optional path to compiled story JSON or .ink source file.
        scene_model: Optional SceneModel to scan for action knot/variable references.

    Returns:
        Dictionary mapping variable names to their default/detected initial values.
    """
    variables: dict[str, Any] = {}

    # 1. Parse compiled Ink JSON global decl if available
    if story_file and story_file.exists():
        if story_file.suffix == ".json":
            try:
                data = json.loads(story_file.read_text(encoding="utf-8"))
                variables.update(_extract_from_ink_json(data=data))
            except Exception as e:
                logger.warning("Could not parse Ink story JSON %s: %s", story_file, e)
        elif story_file.suffix == ".ink":
            try:
                text = story_file.read_text(encoding="utf-8")
                variables.update(_extract_from_ink_source(text=text))
            except Exception as e:
                logger.warning("Could not read Ink source file %s: %s", story_file, e)

    # 2. Extract references from scene hotspot actions
    if scene_model:
        variables.update(_extract_from_scene_hotspots(scene_model=scene_model, existing_vars=set(variables.keys())))

    return variables


def _extract_from_scene_hotspots(*, scene_model: SceneModel, existing_vars: set[str]) -> dict[str, Any]:
    """Scan scene hotspot action mappings for referenced Ink knots."""
    results: dict[str, Any] = {}
    for hs in scene_model.hotspots:
        for action_val in hs.actions.values():
            val_str = str(action_val).strip()
            if val_str.startswith("ink:"):
                knot = val_str[4:].strip()
                if knot and knot not in existing_vars and knot not in results:
                    results[knot] = False
    return results


def _extract_from_ink_json(*, data: dict[str, Any]) -> dict[str, Any]:
    """Parse 'global decl' container from compiled Ink story dictionary."""
    results: dict[str, Any] = {}
    root = data.get("root")
    if not isinstance(root, list):
        return results

    # Global decl is usually inside the dictionary container in root
    decl_container: list[Any] | None = None
    for elem in root:
        if isinstance(elem, dict) and "global decl" in elem:
            decl_container = elem["global decl"]
            break

    if not isinstance(decl_container, list):
        return results

    # The evaluation stack alternates [val, {"VAR=": "var_name"}, ...]
    pending_val: Any = None
    for item in decl_container:
        if isinstance(item, dict) and "VAR=" in item:
            var_name = item["VAR="]
            results[var_name] = pending_val if pending_val is not None else False
            pending_val = None
        elif item not in ("ev", "/ev", "end", "nop", None):
            pending_val = item

    return results


def _extract_from_ink_source(*, text: str) -> dict[str, Any]:
    """Parse VAR declarations from .ink script text."""
    results: dict[str, Any] = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("VAR "):
            parts = line[4:].split("=")
            if parts:
                var_name = parts[0].strip()
                val_str = parts[1].strip() if len(parts) > 1 else "false"
                val: Any = val_str
                if val_str.lower() == "true":
                    val = True
                elif val_str.lower() == "false":
                    val = False
                elif val_str.isdigit():
                    val = int(val_str)
                results[var_name] = val
    return results


def discover_item_catalog(*, project_root: Path | None) -> dict[str, str]:
    """Discover available item catalog (mapping ID -> Name).

    Args:
        project_root: Optional root directory of the project.

    Returns:
        Dictionary mapping item_id to human-readable item name.
    """
    from pacframework.core.inventory.models import InventoryDatabaseModel
    from pacframework.core.json.loader import load_data_file

    candidates: list[Path] = []
    if project_root:
        for ext in ("yaml", "yml", "json"):
            candidates.extend(
                [
                    project_root / "assets" / "data" / f"items.{ext}",
                    project_root / "data" / f"items.{ext}",
                    project_root / "demo_game" / "assets" / "data" / f"items.{ext}",
                ]
            )

    for candidate in candidates:
        if candidate.exists():
            try:
                data = load_data_file(path=candidate)
                # Parse through InventoryDatabaseModel if it has 'items' list
                if isinstance(data, dict) and "items" in data and isinstance(data["items"], list):
                    db = InventoryDatabaseModel.model_validate(data)
                    return {item.id: item.name for item in db.items}

                # Fallback for dictionary mapping {items: {id: details}}
                item_dict = data.get("items", {}) if isinstance(data, dict) else {}
                catalog: dict[str, str] = {}
                for item_id, details in item_dict.items():
                    name = details.get("name", item_id) if isinstance(details, dict) else item_id
                    catalog[item_id] = name
                return catalog
            except Exception as e:
                logger.warning("Failed parsing item catalog %s: %s", candidate, e)

    return {}

