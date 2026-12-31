"""Pydantic data models and YAML serialization helpers for sprite-sheet animation manifests."""

import logging
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

from pacframework.core.json.loader import BINARY_IMAGE_EXTENSIONS, load_data_file

logger = logging.getLogger(__name__)


class FrameSizeModel(BaseModel):
    """Dimensions of an individual animation frame in pixels."""

    width: int = Field(gt=0, description="Width of a single frame in pixels.")
    height: int = Field(gt=0, description="Height of a single frame in pixels.")


class AnimationConfigModel(BaseModel):
    """Configuration for a specific animation sequence."""

    frames: list[int | list[int]] = Field(
        description="List of linear frame indices or [col, row] coordinate pairs in the spritesheet."
    )
    fps: float = Field(gt=0.0, description="Frames per second for this animation.")
    loop: bool = Field(default=True, description="Whether the animation loops automatically.")
    sound_triggers: dict[str, str] = Field(
        default_factory=dict, description="Map of frame index to sound FX file path."
    )


class SpriteDefaultsModel(BaseModel):
    """Global rendering defaults declared in a Sprite-Sheet Manifest."""

    draw_shadow: bool = Field(
        default=False,
        description="Default ground drop shadow rendering flag when unset in a scene.",
    )
    anchor_offset_y: int = Field(
        default=0,
        description="Default vertical pixels from frame bottom to ground-contact base line.",
    )
    elevation: int = Field(
        default=0,
        description="Default height in virtual pixels above the ground plane.",
    )


class ResolvedSpriteVisuals(BaseModel):
    """Effective sprite rendering visuals resolved via 3-tier precedence."""

    model_config = {"frozen": True}

    draw_shadow: bool = Field(description="Effective ground drop shadow rendering flag.")
    anchor_offset_y: int = Field(description="Effective vertical pixels from frame bottom to ground-contact line.")
    elevation: int = Field(description="Effective height in virtual pixels above the ground plane.")


class SpriteManifestModel(BaseModel):
    """Manifest describing a multi-frame sprite sheet and animation states."""

    sprite_id: str = Field(description="Unique identifier for this sprite (e.g. 'player', 'ring').")
    image: str = Field(description="Relative path to the sprite-sheet image file.")
    frame_size: FrameSizeModel = Field(description="Dimensions (width, height) of an individual frame.")
    defaults: SpriteDefaultsModel = Field(
        default_factory=SpriteDefaultsModel,
        description="Optional global rendering defaults inherited by scenes unless overridden.",
    )
    animations: dict[str, AnimationConfigModel] = Field(
        default_factory=dict, description="Dictionary of animation states mapped to their configurations."
    )


def resolve_sprite_visuals(
    *,
    draw_shadow: bool | None,
    anchor_offset_y: int | None,
    elevation: int | None,
    manifest_defaults: SpriteDefaultsModel | None = None,
) -> ResolvedSpriteVisuals:
    """Resolve effective sprite visuals via Scene override -> Manifest default -> Engine fallback.

    Args:
        draw_shadow: Scene-level override for ground drop shadow, or ``None`` to inherit.
        anchor_offset_y: Scene-level override for vertical ground-contact anchor offset, or ``None`` to inherit.
        elevation: Scene-level override for hover/flight elevation, or ``None`` to inherit.
        manifest_defaults: Optional defaults loaded from the Sprite-Sheet Manifest.

    Returns:
        ``ResolvedSpriteVisuals`` containing concrete effective values.
    """
    defaults = manifest_defaults if manifest_defaults is not None else SpriteDefaultsModel()
    return ResolvedSpriteVisuals(
        draw_shadow=draw_shadow if draw_shadow is not None else defaults.draw_shadow,
        anchor_offset_y=anchor_offset_y if anchor_offset_y is not None else defaults.anchor_offset_y,
        elevation=elevation if elevation is not None else defaults.elevation,
    )


def load_sprite_manifest_defaults(*, manifest_path: Path | str) -> SpriteDefaultsModel:
    """Load global rendering defaults from a Sprite-Sheet Manifest without requiring an active GPU context.

    Probes companion ``.yaml``, ``.yml``, and ``.json`` manifest paths when given a binary image path
    or a path without an existing manifest file. Returns ``SpriteDefaultsModel()`` on missing or
    unreadable manifests.

    Args:
        manifest_path: Path to the sprite manifest file or companion sprite image.

    Returns:
        Parsed ``SpriteDefaultsModel`` or engine fallback defaults.
    """
    path = Path(manifest_path)
    if not path.is_file() or path.suffix.lower() in BINARY_IMAGE_EXTENSIONS:
        for ext in (".yaml", ".yml", ".json"):
            candidate = path.with_suffix(ext)
            if candidate.is_file():
                path = candidate
                break

    if not path.is_file() or path.suffix.lower() in BINARY_IMAGE_EXTENSIONS:
        return SpriteDefaultsModel()

    try:
        raw_data = load_data_file(path=path)
        if not isinstance(raw_data, Mapping):
            return SpriteDefaultsModel()
        raw_defaults = raw_data.get("defaults")
        if raw_defaults is None:
            return SpriteDefaultsModel()
        return SpriteDefaultsModel.model_validate(raw_defaults)
    except Exception as exc:
        logger.debug("Falling back to default sprite visuals for '%s': %s", path, exc)
        return SpriteDefaultsModel()


class _SpriteManifestYamlDumper(yaml.SafeDumper):
    """SafeDumper formatting 2-element integer [col, row] frame coordinates as inline flow sequences."""


def _represent_manifest_list(  # ruff: ignore[too-many-positional-arguments]
    dumper: yaml.SafeDumper,
    data: list[Any],
) -> yaml.Node:
    """Serialize 2-element integer coordinate pairs in inline flow style and outer lists in block style."""
    is_coord_pair = len(data) == 2 and all(isinstance(elem, int) and not isinstance(elem, bool) for elem in data)
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=is_coord_pair)


_SpriteManifestYamlDumper.add_representer(list, _represent_manifest_list)


def dump_sprite_manifest_yaml(*, manifest_data: Mapping[str, Any]) -> str:
    """Serialize a sprite-sheet manifest mapping to readable YAML with inline ``[col, row]`` frame pairs.

    Args:
        manifest_data: Sprite-sheet manifest dictionary matching ``SpriteManifestModel``.

    Returns:
        UTF-8 YAML string with block-style sections and inline flow tuples for ``[col, row]`` frames.
    """
    return yaml.dump(
        dict(manifest_data),
        Dumper=_SpriteManifestYamlDumper,
        sort_keys=False,
        default_flow_style=False,
    )


__all__ = [
    "AnimationConfigModel",
    "FrameSizeModel",
    "ResolvedSpriteVisuals",
    "SpriteDefaultsModel",
    "SpriteManifestModel",
    "dump_sprite_manifest_yaml",
    "load_sprite_manifest_defaults",
    "resolve_sprite_visuals",
]
