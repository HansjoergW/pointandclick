"""Object-Sheet Manifest models, region resolution, and sub-region texture loader.

Provides declarative YAML/JSON manifest models for composite Object Sheet images,
shared Arcade-independent region resolution for both pacframework and pacdesigner,
and cached Arcade Texture cropping for static and moving image drawables.
"""

from pathlib import Path
from typing import Any

import arcade
import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator

from pacframework.core.json.loader import load_data_file
from pacframework.exceptions import AssetNotFoundError, InvalidAssetManifestError

MANIFEST_EXTENSIONS: frozenset[str] = frozenset({".yaml", ".yml"})

_OBJECT_SHEET_TEXTURE_CACHE: dict[tuple[Path, str | None, bool, bool], arcade.Texture] = {}


class ObjectRegionModel(BaseModel):
    """Integer top-left pixel bounding region of a named object inside an Object Sheet."""

    x: int = Field(ge=0, description="Top-left integer X pixel coordinate within the Object Sheet.")
    y: int = Field(ge=0, description="Top-left integer Y pixel coordinate within the Object Sheet.")
    width: int = Field(gt=0, description="Integer pixel width of the cropped object region.")
    height: int = Field(gt=0, description="Integer pixel height of the cropped object region.")

    @field_validator("x", "y", "width", "height", mode="before")
    @classmethod
    def reject_bool_and_fractional_float(cls, value: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Reject boolean values and fractional floats per DR-007 integer pixel semantics."""
        if isinstance(value, bool):
            raise ValueError("Boolean values are not valid pixel coordinates.")
        if isinstance(value, float) and not value.is_integer():
            raise ValueError(f"Fractional float '{value}' is not a valid integer pixel coordinate.")
        return value


class ObjectSheetManifestModel(BaseModel):
    """Declarative Object-Sheet Manifest mapping named object IDs to cropped pixel regions."""

    sheet_id: str = Field(min_length=1, description="Unique identifier for the Object Sheet.")
    image: str = Field(min_length=1, description="Relative path to the backing Object Sheet image.")
    objects: dict[str, ObjectRegionModel] = Field(
        default_factory=dict,
        description="Mapping of object_id keys to integer pixel regions.",
    )


def _resolve_asset_path(
    *,
    raw_path: str,
    assets_path: Path | None = None,
    scene_bundle_dir: Path | None = None,
) -> Path:
    """Resolve a raw asset path using Scene-Local-First semantics with optional assets root fallback.

    Args:
        raw_path: Relative or absolute asset path string.
        assets_path: Optional assets root directory for fallback resolution.
        scene_bundle_dir: Optional owning Scene Bundle directory checked before assets_path.

    Returns:
        First existing candidate Path, or Path(raw_path) if none exists.
    """
    path = Path(raw_path)
    candidates: list[Path] = []
    is_shared_prefixed = bool(path.parts) and path.parts[0] == "shared"
    if not path.is_absolute() and not is_shared_prefixed and scene_bundle_dir is not None:
        candidates.append(scene_bundle_dir / path)
    candidates.append(path)
    if assets_path is not None:
        candidates.append(assets_path / path)
        if len(path.parts) > 1:
            candidates.append(assets_path / Path(*path.parts[1:]))
    return next((candidate for candidate in candidates if candidate.exists()), path)


def resolve_object_sheet_region(
    *,
    manifest_path: Path,
    object_id: str,
    assets_path: Path | None = None,
    scene_bundle_dir: Path | None = None,
) -> tuple[Path, ObjectRegionModel]:
    """Parse an Object-Sheet Manifest and resolve the backing image path and region for an object ID.

    This helper is purely declarative (no Arcade or Qt dependencies) and shared between
    pacframework and pacdesigner.

    Args:
        manifest_path: Path to the Object-Sheet Manifest YAML/JSON file.
        object_id: Named object identifier inside the manifest's objects mapping.
        assets_path: Optional assets root directory for path resolution fallback.

    Returns:
        Tuple of (resolved_backing_image_path, ObjectRegionModel).

    Raises:
        AssetNotFoundError: If the manifest file or backing image file cannot be found.
        InvalidAssetManifestError: If the manifest is malformed, invalid against schema,
            or does not contain the requested object_id.
    """
    resolved_manifest = _resolve_asset_path(
        raw_path=str(manifest_path),
        assets_path=assets_path,
        scene_bundle_dir=scene_bundle_dir,
    )
    if not resolved_manifest.is_file():
        raise AssetNotFoundError(asset_path=str(manifest_path))

    try:
        raw_data = load_data_file(path=resolved_manifest)
    except InvalidAssetManifestError:
        raise
    except FileNotFoundError as exc:
        raise AssetNotFoundError(asset_path=str(resolved_manifest)) from exc
    except (ValueError, OSError, yaml.YAMLError) as exc:
        raise InvalidAssetManifestError(file_path=str(resolved_manifest), message=str(exc)) from exc

    try:
        manifest = ObjectSheetManifestModel.model_validate(raw_data)
    except ValidationError as exc:
        raise InvalidAssetManifestError(file_path=str(resolved_manifest), message=str(exc)) from exc

    if object_id not in manifest.objects:
        raise InvalidAssetManifestError(
            file_path=str(resolved_manifest),
            message=f"Unknown object_id '{object_id}' in Object Sheet '{manifest.sheet_id}'.",
        )

    region = manifest.objects[object_id]
    manifest_relative_image = resolved_manifest.parent / manifest.image
    if manifest_relative_image.is_file():
        return manifest_relative_image, region

    if assets_path is not None:
        fallback_image = _resolve_asset_path(raw_path=manifest.image, assets_path=assets_path)
        if fallback_image.is_file():
            return fallback_image, region

    raise AssetNotFoundError(asset_path=str(manifest_relative_image))


def clear_object_sheet_texture_cache() -> None:
    """Clear the cached static and cropped Object-Sheet Arcade textures."""
    _OBJECT_SHEET_TEXTURE_CACHE.clear()


def _apply_texture_flip(*, texture: arcade.Texture, flip_x: bool, flip_y: bool) -> arcade.Texture:
    """Apply horizontal and/or vertical mirroring to an Arcade texture at load time."""
    result = texture
    if flip_x:
        result = result.flip_left_right()
    if flip_y:
        result = result.flip_top_bottom()
    return result


def load_static_image_texture(
    *,
    image: str,
    object_id: str | None = None,
    assets_path: Path | None = None,
    scene_bundle_dir: Path | None = None,
    flip_x: bool = False,
    flip_y: bool = False,
) -> arcade.Texture:
    """Load a standalone image texture or a cropped Object-Sheet sub-region texture.

    Args:
        image: Relative or absolute path to a standalone image or Object-Sheet Manifest.
        object_id: Optional named object identifier when image references an Object-Sheet Manifest.
        assets_path: Optional assets root directory for path resolution.
        flip_x: Whether to mirror the loaded texture horizontally at load time.
        flip_y: Whether to mirror the loaded texture vertically at load time.

    Returns:
        Loaded (and cropped/mirrored, when configured) arcade.Texture instance.

    Raises:
        AssetNotFoundError: If the manifest or backing image cannot be found.
        InvalidAssetManifestError: If the manifest is invalid, object_id is missing/unknown,
            or the region exceeds the backing image dimensions.
    """
    is_manifest = Path(image).suffix.lower() in MANIFEST_EXTENSIONS
    if object_id is None:
        if is_manifest:
            raise InvalidAssetManifestError(
                file_path=image,
                message="Object-Sheet Manifest requires a non-empty object_id.",
            )
        resolved = _resolve_asset_path(
            raw_path=image,
            assets_path=assets_path,
            scene_bundle_dir=scene_bundle_dir,
        )
        cache_key = (resolved.resolve(), None, flip_x, flip_y)
        cached_texture = _OBJECT_SHEET_TEXTURE_CACHE.get(cache_key)
        if cached_texture is not None:
            return cached_texture
        target: Path | str = resolved if resolved.exists() else image
        loaded = _apply_texture_flip(texture=arcade.load_texture(target), flip_x=flip_x, flip_y=flip_y)
        _OBJECT_SHEET_TEXTURE_CACHE[cache_key] = loaded
        return loaded

    if not object_id.strip():
        raise InvalidAssetManifestError(
            file_path=image,
            message="object_id must be a non-empty string.",
        )

    resolved_manifest = _resolve_asset_path(
        raw_path=image,
        assets_path=assets_path,
        scene_bundle_dir=scene_bundle_dir,
    )
    cache_key = (resolved_manifest.resolve(), object_id, flip_x, flip_y)
    cached_texture = _OBJECT_SHEET_TEXTURE_CACHE.get(cache_key)
    if cached_texture is not None:
        return cached_texture

    backing_image_path, region = resolve_object_sheet_region(
        manifest_path=resolved_manifest,
        object_id=object_id,
        assets_path=assets_path,
        scene_bundle_dir=scene_bundle_dir,
    )
    full_texture = arcade.load_texture(backing_image_path)
    if region.x + region.width > full_texture.width or region.y + region.height > full_texture.height:
        raise InvalidAssetManifestError(
            file_path=str(resolved_manifest),
            message=(
                f"Region '{object_id}' ({region.x}, {region.y}, {region.width}x{region.height}) "
                f"exceeds backing image bounds ({full_texture.width}x{full_texture.height})."
            ),
        )

    cropped_texture = full_texture.crop(region.x, region.y, region.width, region.height)
    final_texture = _apply_texture_flip(texture=cropped_texture, flip_x=flip_x, flip_y=flip_y)
    _OBJECT_SHEET_TEXTURE_CACHE[cache_key] = final_texture
    return final_texture


__all__ = [
    "MANIFEST_EXTENSIONS",
    "ObjectRegionModel",
    "ObjectSheetManifestModel",
    "clear_object_sheet_texture_cache",
    "load_static_image_texture",
    "resolve_object_sheet_region",
]
