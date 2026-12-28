"""Hard media manifest validators (Object-Sheet and Sprite-Sheet) for PAC game projects."""

from pathlib import Path

from PIL import Image
from pydantic import ValidationError

from pacframework.core.json.loader import load_data_file
from pacframework.rendering.animation.models import SpriteManifestModel
from pacframework.rendering.object_sheet import ObjectSheetManifestModel

_MANIFEST_EXTENSIONS = {".yaml", ".yml", ".json"}
_DEFINITION_SUFFIX = "_definition"


def _discover_manifest_files(
    *,
    game_root: Path,
    subdir_name: str,
    skip_definitions: bool = False,
) -> list[Path]:
    """Discover YAML/JSON manifest files under shared and scene-bundle subdirectories.

    Args:
        game_root: Root directory of the game project.
        subdir_name: Subdirectory name to scan (e.g. ``objects`` or ``sprites``).
        skip_definitions: When True, skip non-manifest build configs ending in ``_definition``.

    Returns:
        Sorted list of unique candidate manifest file paths.
    """
    assets_dir = game_root / "assets"
    if not assets_dir.is_dir():
        return []

    roots: list[Path] = []
    shared_dir = assets_dir / "shared" / subdir_name
    if shared_dir.is_dir():
        roots.append(shared_dir)

    scenes_dir = assets_dir / "scenes"
    if scenes_dir.is_dir():
        for candidate_dir in scenes_dir.rglob(subdir_name):
            if candidate_dir.is_dir():
                roots.append(candidate_dir)

    discovered: set[Path] = set()
    for root in roots:
        for file_path in root.rglob("*"):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in _MANIFEST_EXTENSIONS:
                continue
            if skip_definitions and file_path.stem.endswith(_DEFINITION_SUFFIX):
                continue
            discovered.add(file_path)

    return sorted(discovered)


def _resolve_backing_image(*, manifest_path: Path, image_rel_path: str, assets_dir: Path) -> Path:
    """Resolve the backing PNG path for a manifest relative to its folder or assets_dir.

    Args:
        manifest_path: Path to the manifest YAML/JSON file.
        image_rel_path: Raw ``image`` field string from the manifest.
        assets_dir: Project ``assets/`` directory for fallback resolution.

    Returns:
        Resolved image Path (preferring existing local file, then assets_dir fallback).
    """
    local_candidate = manifest_path.parent / image_rel_path
    if local_candidate.is_file():
        return local_candidate

    assets_candidate = assets_dir / image_rel_path
    if assets_candidate.is_file():
        return assets_candidate

    return local_candidate


def validate_object_sheet_manifests(*, game_root: Path) -> None:
    """Validate all Object-Sheet Manifests, backing PNGs, and pixel region bounds (DOC-OBJ-001).

    Args:
        game_root: Root directory of the game project.

    Raises:
        AssertionError: If any manifest fails schema validation, lacks its backing PNG,
            cannot be opened by Pillow, or declares a region outside image bounds.
    """
    manifests = _discover_manifest_files(game_root=game_root, subdir_name="objects")
    if not manifests:
        return

    assets_dir = game_root / "assets"
    errors: list[str] = []

    for manifest_path in manifests:
        rel_manifest = manifest_path.relative_to(game_root).as_posix()
        try:
            raw_data = load_data_file(path=manifest_path)
            manifest = ObjectSheetManifestModel.model_validate(raw_data)
        except (ValueError, ValidationError, OSError) as exc:
            errors.append(f"{rel_manifest}: invalid ObjectSheetManifestModel ({exc})")
            continue

        image_path = _resolve_backing_image(
            manifest_path=manifest_path,
            image_rel_path=manifest.image,
            assets_dir=assets_dir,
        )
        if not image_path.is_file():
            errors.append(f"{rel_manifest}: backing image '{manifest.image}' not found at '{image_path}'")
            continue

        try:
            with Image.open(image_path) as img:
                img_width, img_height = img.size
        except OSError as exc:
            errors.append(f"{rel_manifest}: failed to read backing image '{image_path}' ({exc})")
            continue

        for obj_id, region in manifest.objects.items():
            right = region.x + region.width
            bottom = region.y + region.height
            if right > img_width or bottom > img_height:
                errors.append(
                    f"{rel_manifest}: object '{obj_id}' region "
                    f"(x={region.x}, y={region.y}, w={region.width}, h={region.height}) "
                    f"exceeds backing image bounds ({img_width}x{img_height})"
                )

    if errors:
        raise AssertionError(
            "[DOC-OBJ-001] Object-Sheet Manifest validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
        )


def _validate_sprite_frames(
    *,
    rel_manifest: str,
    manifest: SpriteManifestModel,
    img_width: int,
    img_height: int,
) -> list[str]:
    """Validate that all declared animation frame coordinates fit within the backing PNG grid.

    Args:
        rel_manifest: POSIX path to the manifest relative to game_root.
        manifest: Validated SpriteManifestModel.
        img_width: Backing spritesheet pixel width.
        img_height: Backing spritesheet pixel height.

    Returns:
        List of descriptive bound/format error messages (empty when valid).
    """
    errors: list[str] = []
    frame_w = manifest.frame_size.width
    frame_h = manifest.frame_size.height

    if frame_w <= 0 or frame_h <= 0:
        return [f"{rel_manifest}: frame_size ({frame_w}x{frame_h}) must be positive"]
    if frame_w > img_width or frame_h > img_height:
        return [
            f"{rel_manifest}: frame_size ({frame_w}x{frame_h}) exceeds backing image bounds ({img_width}x{img_height})"
        ]

    cols = img_width // frame_w
    rows = img_height // frame_h

    for anim_name, anim_cfg in manifest.animations.items():
        for frame_def in anim_cfg.frames:
            if isinstance(frame_def, int):
                if frame_def < 0:
                    errors.append(f"{rel_manifest}: animation '{anim_name}' has negative frame index {frame_def}")
                    continue
                col = frame_def % cols
                row = frame_def // cols
            elif len(frame_def) == 2:
                col, row = frame_def[0], frame_def[1]
            else:
                errors.append(f"{rel_manifest}: animation '{anim_name}' has invalid frame definition {frame_def!r}")
                continue

            if col < 0 or row < 0 or col >= cols or row >= rows:
                errors.append(
                    f"{rel_manifest}: animation '{anim_name}' frame {frame_def!r} "
                    f"(col={col}, row={row}) is out of grid bounds ({cols}x{rows} for "
                    f"{img_width}x{img_height} sheet with {frame_w}x{frame_h} frames)"
                )

    return errors


def validate_sprite_manifests(*, game_root: Path) -> None:
    """Validate all Sprite-Sheet Manifests, backing PNGs, and frame grid bounds (DOC-SPR-001).

    Skips non-manifest build configurations such as ``*_definition.{yaml,yml,json}``.

    Args:
        game_root: Root directory of the game project.

    Raises:
        AssertionError: If any manifest fails schema validation, lacks its backing PNG,
            cannot be opened by Pillow, or references out-of-bounds frame coordinates.
    """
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
        rel_manifest = manifest_path.relative_to(game_root).as_posix()
        try:
            raw_data = load_data_file(path=manifest_path)
        except (ValueError, OSError) as exc:
            errors.append(f"{rel_manifest}: failed to parse Sprite-Sheet Manifest ({exc})")
            continue

        # Skip LPC builder definition configs that do not declare runtime sprite fields
        if "layers" in raw_data and "frame_size" not in raw_data and "animations" not in raw_data:
            continue

        try:
            manifest = SpriteManifestModel.model_validate(raw_data)
        except ValidationError as exc:
            errors.append(f"{rel_manifest}: invalid SpriteManifestModel ({exc})")
            continue

        image_path = _resolve_backing_image(
            manifest_path=manifest_path,
            image_rel_path=manifest.image,
            assets_dir=assets_dir,
        )
        if not image_path.is_file():
            errors.append(f"{rel_manifest}: backing image '{manifest.image}' not found at '{image_path}'")
            continue

        try:
            with Image.open(image_path) as img:
                img_width, img_height = img.size
        except OSError as exc:
            errors.append(f"{rel_manifest}: failed to read backing image '{image_path}' ({exc})")
            continue

        errors.extend(
            _validate_sprite_frames(
                rel_manifest=rel_manifest,
                manifest=manifest,
                img_width=img_width,
                img_height=img_height,
            )
        )

    if errors:
        raise AssertionError(
            "[DOC-SPR-001] Sprite-Sheet Manifest validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
        )
