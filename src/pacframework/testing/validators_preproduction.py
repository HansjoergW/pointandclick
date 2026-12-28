"""Pre-production lifecycle sync validators (doc/ to assets/) for PAC game projects."""

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image
from pydantic import ValidationError

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.inventory.naming import item_id_to_var_name
from pacframework.core.json.loader import SceneLoader, load_data_file
from pacframework.rendering.animation.models import SpriteManifestModel
from pacframework.testing.validators_media import (
    _discover_manifest_files,
    _resolve_backing_image,
)

_LPC_STANDARD_SIZE = (832, 1344)
_PLACEHOLDER_STORYBOARD_TOKENS = frozenset({"example_zone", "example_scene", "template"})

_RESOLUTION_RE = re.compile(r"Virtual\s+Resolution:?(?:\*\*)?:?\s*`?(\d+)\s*[x\u00d7]\s*(\d+)`?", re.IGNORECASE)
_PIXEL_FILTER_RE = re.compile(r"pixel_perfect_filter\s*:\s*(true|false)", re.IGNORECASE)
_INK_VAR_RE = re.compile(r"^\s*VAR\s+([A-Za-z_][A-Za-z0-9_]*)\s*=", re.MULTILINE)
_PLACEHOLDER_ITEMS = frozenset({"item.example_key"})
_PLACEHOLDER_FLAGS = frozenset({"example_door_unlocked"})


def _is_placeholder_token(*, value: str, extra_placeholders: frozenset[str] = frozenset()) -> bool:
    """Return True if a Markdown table token is an unedited template placeholder."""
    stripped = value.strip().strip("`")
    if not stripped or stripped in extra_placeholders:
        return True
    return "<" in stripped or ">" in stripped or "[" in stripped or "]" in stripped


def _parse_markdown_table_rows(*, content: str) -> list[list[str]]:
    """Extract non-header, non-separator rows from Markdown tables."""
    rows: list[list[str]] = []
    in_table = False
    passed_separator = False
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line.startswith("|") or not line.endswith("|"):
            in_table = False
            passed_separator = False
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not in_table:
            in_table = True
            passed_separator = False
            continue
        if not passed_separator:
            if all(set(cell.replace(" ", "")) <= {"-", ":"} and "-" in cell for cell in cells):
                passed_separator = True
            continue
        rows.append(cells)
    return rows


def validate_game_scope_config_sync(*, game_root: Path, config: PACGameConfig) -> None:
    """Validate that doc/00_concept/game_scope.md matches game_config resolution settings (PRE-CFG-001).

    Args:
        game_root: Root directory of the game project.
        config: Loaded PACGameConfig instance.

    Raises:
        AssertionError: If declared virtual resolution or pixel_perfect_filter contradicts game_config.
    """
    scope_path = game_root / "doc" / "00_concept" / "game_scope.md"
    if not scope_path.is_file():
        return

    content = scope_path.read_text(encoding="utf-8")
    res_match = _RESOLUTION_RE.search(string=content)
    if res_match is not None:
        doc_w, doc_h = int(res_match.group(1)), int(res_match.group(2))
        actual_w, actual_h = config.resolution.virtual_width, config.resolution.virtual_height
        if (doc_w, doc_h) != (actual_w, actual_h):
            msg = (
                f"[PRE-CFG-001] Virtual Resolution mismatch: {scope_path.name} declares "
                f"{doc_w}x{doc_h}, but game_config declares {actual_w}x{actual_h}."
            )
            raise AssertionError(msg)

    filter_match = _PIXEL_FILTER_RE.search(string=content)
    if filter_match is not None:
        doc_filter = filter_match.group(1).lower() == "true"
        actual_filter = config.resolution.pixel_perfect_filter
        if doc_filter != actual_filter:
            msg = (
                f"[PRE-CFG-001] pixel_perfect_filter mismatch: {scope_path.name} declares "
                f"{doc_filter}, but game_config declares {actual_filter}."
            )
            raise AssertionError(msg)


def _collect_documented_items(*, items_design_path: Path) -> set[str]:
    """Parse non-placeholder items from items_design.md and verify DR-006 row formatting."""
    if not items_design_path.is_file():
        return set()

    documented_items: set[str] = set()
    for cells in _parse_markdown_table_rows(content=items_design_path.read_text(encoding="utf-8")):
        if len(cells) < 2:
            continue
        item_id, ink_var = cells[0], cells[1]
        if _is_placeholder_token(value=item_id, extra_placeholders=_PLACEHOLDER_ITEMS):
            continue
        if not item_id.startswith("item."):
            msg = (
                f"[PRE-PUZ-001] Item ID '{item_id}' in {items_design_path.name} "
                "violates DR-006 (must start with 'item.')."
            )
            raise AssertionError(msg)
        expected_var = item_id_to_var_name(item_id=item_id)
        if ink_var != expected_var:
            msg = (
                f"[PRE-PUZ-001] Item '{item_id}' in {items_design_path.name} declares Ink variable "
                f"'{ink_var}', expected '{expected_var}' (DR-006)."
            )
            raise AssertionError(msg)
        documented_items.add(item_id)
    return documented_items


def _collect_documented_flags(*, state_flags_path: Path) -> set[str]:
    """Parse non-placeholder Ink global VAR names from state_flags.md."""
    if not state_flags_path.is_file():
        return set()

    flags: set[str] = set()
    for cells in _parse_markdown_table_rows(content=state_flags_path.read_text(encoding="utf-8")):
        if not cells:
            continue
        flag_name = cells[0]
        if _is_placeholder_token(value=flag_name, extra_placeholders=_PLACEHOLDER_FLAGS):
            continue
        flags.add(flag_name)
    return flags


def _check_runtime_items_sync(
    *,
    documented_items: set[str],
    items_design_exists: bool,
    items_file: Path | None,
) -> None:
    """Verify bidirectional sync between items_design.md and runtime items.{yaml,yml,json}."""
    if not items_design_exists or items_file is None or not items_file.is_file():
        return

    items_data: Any = load_data_file(path=items_file)
    raw_items: list[dict[str, Any]] = items_data.get("items", []) if isinstance(items_data, dict) else []
    runtime_items = {str(entry.get("id", "")) for entry in raw_items if isinstance(entry, dict) and entry.get("id")}

    missing_in_runtime = sorted(documented_items - runtime_items)
    if missing_in_runtime:
        msg = f"[PRE-PUZ-001] Items in items_design.md missing from {items_file.name}: {missing_in_runtime}"
        raise AssertionError(msg)

    undocumented = sorted(runtime_items - documented_items)
    if undocumented:
        msg = f"[PRE-PUZ-001] Runtime items in {items_file.name} missing from items_design.md: {undocumented}"
        raise AssertionError(msg)


def validate_preproduction_puzzle_sync(*, game_root: Path, config: PACGameConfig) -> None:
    """Validate DR-006 and state flag sync between doc/02_puzzles/ and runtime assets (PRE-PUZ-001).

    Args:
        game_root: Root directory of the game project.
        config: Loaded PACGameConfig instance.

    Raises:
        AssertionError: If items_design.md, state_flags.md, items.yaml, or common.ink are out of sync.
    """
    puzzles_dir = game_root / "doc" / "02_puzzles"
    if not puzzles_dir.is_dir():
        return

    items_design_path = puzzles_dir / "items_design.md"
    documented_items = _collect_documented_items(items_design_path=items_design_path)
    documented_flags = _collect_documented_flags(state_flags_path=puzzles_dir / "state_flags.md")
    _check_runtime_items_sync(
        documented_items=documented_items,
        items_design_exists=items_design_path.is_file(),
        items_file=config.items_file,
    )

    shared_root = config.shared_dir if config.shared_dir is not None else game_root / "assets" / "shared"
    common_ink = shared_root / "story" / "common.ink"
    if not common_ink.is_file():
        return

    declared_vars = set(_INK_VAR_RE.findall(string=common_ink.read_text(encoding="utf-8")))
    expected_item_vars = {item_id_to_var_name(item_id=item_id) for item_id in documented_items}
    expected_vars = expected_item_vars | documented_flags
    missing_vars = sorted(expected_vars - declared_vars)
    if missing_vars:
        msg = f"[PRE-PUZ-001] Ink variables from doc/02_puzzles/ missing in {common_ink.name}: {missing_vars}"
        raise AssertionError(msg)


def validate_asset_tracker_scene_coverage(*, game_root: Path, config: PACGameConfig) -> None:
    """Validate that every discovered Scene Bundle is tracked in doc/06_production/asset_tracker.md (PRE-TRK-001).

    Args:
        game_root: Root directory of the game project.
        config: Loaded PACGameConfig instance.

    Raises:
        AssertionError: If any Scene Bundle under assets/scenes/ is absent from asset_tracker.md.
    """
    tracker_path = game_root / "doc" / "06_production" / "asset_tracker.md"
    if not tracker_path.is_file():
        return
    if config.scenes_dir is None or not config.scenes_dir.is_dir():
        return

    bundles = SceneLoader.discover_scene_bundles(scenes_path=config.scenes_dir)
    if not bundles:
        return

    tracker_content = tracker_path.read_text(encoding="utf-8")
    untracked: list[str] = []
    for bundle in bundles:
        pattern = re.compile(rf"(?:[`*]|(?<=[\s|])){re.escape(bundle.scene_id)}(?:[`*]|(?=[\s|]))")
        if pattern.search(string=tracker_content) is None:
            untracked.append(bundle.scene_id)

    if untracked:
        msg = f"[PRE-TRK-001] Scene Bundles missing from {tracker_path.name}: {sorted(untracked)}"
        raise AssertionError(msg)


def _discover_storyboard_briefs(*, zones_dir: Path) -> list[tuple[str, str]]:
    """Collect non-placeholder (zone, scene_id) pairs from storyboard scene_brief.md files."""
    briefs: list[tuple[str, str]] = []
    for brief_path in sorted(zones_dir.glob("*/*/scene_brief.md")):
        scene_id = brief_path.parent.name
        zone = brief_path.parent.parent.name
        if _is_placeholder_token(value=zone, extra_placeholders=_PLACEHOLDER_STORYBOARD_TOKENS):
            continue
        if _is_placeholder_token(value=scene_id, extra_placeholders=_PLACEHOLDER_STORYBOARD_TOKENS):
            continue
        content = brief_path.read_text(encoding="utf-8")
        if "Status: Template" in content or "status: template" in content:
            continue
        briefs.append((zone, scene_id))
    return briefs


def validate_storyboard_bundle_sync(*, game_root: Path) -> None:
    """Validate storyboard scene briefs against asset_tracker.md and Scene Bundle zones (PRE-STB-001).

    Args:
        game_root: Root directory of the game project.

    Raises:
        AssertionError: If any non-placeholder scene brief is missing from asset_tracker.md
            or disagrees with the zone of its runtime Scene Bundle under assets/scenes/.
    """
    zones_dir = game_root / "doc" / "04_storyboard" / "zones"
    if not zones_dir.is_dir():
        return

    briefs = _discover_storyboard_briefs(zones_dir=zones_dir)
    if not briefs:
        return

    errors: list[str] = []
    tracker_path = game_root / "doc" / "06_production" / "asset_tracker.md"
    if tracker_path.is_file():
        tracker_content = tracker_path.read_text(encoding="utf-8")
        for zone, scene_id in briefs:
            pattern = re.compile(rf"(?:[`*]|(?<=[\s|])){re.escape(scene_id)}(?:[`*]|(?=[\s|]))")
            if pattern.search(string=tracker_content) is None:
                errors.append(
                    f"Storyboard brief '{zone}/{scene_id}/scene_brief.md' is missing from {tracker_path.name}"
                )

    scenes_dir = game_root / "assets" / "scenes"
    if scenes_dir.is_dir():
        bundles = SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)
        bundle_zones = {bundle.scene_id: bundle.zone for bundle in bundles}
        for zone, scene_id in briefs:
            if scene_id in bundle_zones and bundle_zones[scene_id] != zone:
                errors.append(
                    f"Storyboard brief '{zone}/{scene_id}' mismatches runtime Scene Bundle zone "
                    f"'{bundle_zones[scene_id]}'"
                )

    if errors:
        raise AssertionError(
            "[PRE-STB-001] Storyboard-to-Scene-Bundle sync failed:\n" + "\n".join(f"  - {err}" for err in errors)
        )


def validate_lpc_sprite_credits(*, game_root: Path) -> None:
    """Validate companion LPC attribution files for standard 832x1344 spritesheets (PRE-LPC-001).

    Silent no-op when canonical pre-production directories (``doc/03_art_bible/`` or
    ``doc/06_production/``) do not exist under ``<game_root>/doc/``.

    Args:
        game_root: Root directory of the game project.

    Raises:
        AssertionError: If any standard 832x1344 LPC sprite sheet lacks non-empty
            ``<stem>_credits.csv`` or ``<stem>_credits.txt`` files in its directory.
    """
    doc_dir = game_root / "doc"
    if not ((doc_dir / "03_art_bible").is_dir() or (doc_dir / "06_production").is_dir()):
        return

    manifests = _discover_manifest_files(
        game_root=game_root,
        subdir_name="sprites",
        skip_definitions=True,
    )
    if not manifests:
        return

    assets_dir = game_root / "assets"
    errors: list[str] = []

    for manifest_path in manifests:
        try:
            raw_data = load_data_file(path=manifest_path)
            if "layers" in raw_data and "frame_size" not in raw_data and "animations" not in raw_data:
                continue
            manifest = SpriteManifestModel.model_validate(raw_data)
        except (ValueError, ValidationError, OSError):
            continue

        image_path = _resolve_backing_image(
            manifest_path=manifest_path,
            image_rel_path=manifest.image,
            assets_dir=assets_dir,
        )
        if not image_path.is_file():
            continue

        try:
            with Image.open(image_path) as img:
                if img.size != _LPC_STANDARD_SIZE:
                    continue
        except OSError:
            continue

        rel_manifest = manifest_path.relative_to(game_root).as_posix()
        stem = manifest_path.stem
        for suffix in ("_credits.csv", "_credits.txt"):
            credit_path = manifest_path.parent / f"{stem}{suffix}"
            if not credit_path.is_file() or not credit_path.read_text(encoding="utf-8").strip():
                errors.append(f"{rel_manifest}: missing or empty LPC attribution file '{credit_path.name}'")

    if errors:
        raise AssertionError(
            "[PRE-LPC-001] LPC sprite attribution validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
        )


def build_preproduction_checks(*, game_root: Path, config: PACGameConfig) -> list[tuple[str, str, Callable[[], None]]]:
    """Build (test_name, compliance_id, check_callable) tuples for pre-production lifecycle validation.

    Args:
        game_root: Root directory of the game project.
        config: Loaded PACGameConfig instance.

    Returns:
        List of compliance check descriptors when `<game_root>/doc/` exists, else an empty list.
    """
    if not (game_root / "doc").is_dir():
        return []
    return [
        (
            "test_preproduction_game_scope_sync",
            "PRE-CFG-001",
            lambda: validate_game_scope_config_sync(game_root=game_root, config=config),
        ),
        (
            "test_preproduction_puzzle_sync",
            "PRE-PUZ-001",
            lambda: validate_preproduction_puzzle_sync(game_root=game_root, config=config),
        ),
        (
            "test_preproduction_asset_tracker_coverage",
            "PRE-TRK-001",
            lambda: validate_asset_tracker_scene_coverage(game_root=game_root, config=config),
        ),
        (
            "test_preproduction_storyboard_bundle_sync",
            "PRE-STB-001",
            lambda: validate_storyboard_bundle_sync(game_root=game_root),
        ),
        (
            "test_preproduction_lpc_sprite_credits",
            "PRE-LPC-001",
            lambda: validate_lpc_sprite_credits(game_root=game_root),
        ),
    ]
