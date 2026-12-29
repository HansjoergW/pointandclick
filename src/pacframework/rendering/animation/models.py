"""Pydantic data models and YAML serialization helpers for sprite-sheet animation manifests."""

from collections.abc import Mapping
from typing import Any

import yaml
from pydantic import BaseModel, Field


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


class SpriteManifestModel(BaseModel):
    """Manifest describing a multi-frame sprite sheet and animation states."""

    sprite_id: str = Field(description="Unique identifier for this sprite (e.g. 'player', 'ring').")
    image: str = Field(description="Relative path to the sprite-sheet image file.")
    frame_size: FrameSizeModel = Field(description="Dimensions (width, height) of an individual frame.")
    animations: dict[str, AnimationConfigModel] = Field(
        default_factory=dict, description="Dictionary of animation states mapped to their configurations."
    )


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
    "SpriteManifestModel",
    "dump_sprite_manifest_yaml",
]
