"""Lightweight spritesheet YAML manifest parser for inspector dialogs and previews."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class AnimationClipData:
    """Parsed animation clip metadata."""

    name: str
    frames: list[tuple[int, int]]
    fps: float
    loop: bool


@dataclass(frozen=True)
class SpriteSheetManifestData:
    """Parsed spritesheet manifest metadata."""

    sprite_id: str
    image_rel_path: str
    image_abs_path: Path
    frame_width: int
    frame_height: int
    animations: dict[str, AnimationClipData]

    @property
    def primary_animation_name(self) -> str | None:
        """Return the prioritized default animation name in the manifest.

        Priority order (case-insensitive):
        1. An animation named 'loop'
        2. First animation ending with 'south' (e.g. 'walk_south', 'idle_south')
        3. First animation defined in the manifest
        """
        if not self.animations:
            return None

        # Priority 1: "loop"
        for name in self.animations:
            if name.lower() == "loop":
                return name

        # Priority 2: ends with "south"
        for name in self.animations:
            if name.lower().endswith("south"):
                return name

        # Priority 3: first defined animation
        return next(iter(self.animations.keys()))

    @property
    def primary_clip(self) -> AnimationClipData | None:
        """Return the primary animation clip, if any."""
        name = self.primary_animation_name
        if name is None:
            return None
        return self.animations.get(name)


def _parse_frame_size(*, raw_size: Any) -> tuple[int, int] | None:
    """Extract width and height from raw frame_size dictionary."""
    if not isinstance(raw_size, dict):
        return None
    try:
        width = int(raw_size.get("width", 0))
        height = int(raw_size.get("height", 0))
        if width > 0 and height > 0:
            return (width, height)
    except (ValueError, TypeError):
        pass
    return None


def _parse_clip_frames(*, raw_frames: Any) -> list[tuple[int, int]]:
    """Parse list of column and row frame coordinates."""
    if not isinstance(raw_frames, list):
        return []
    frames: list[tuple[int, int]] = []
    for item in raw_frames:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            try:
                frames.append((int(item[0]), int(item[1])))
            except (ValueError, TypeError):
                continue
    return frames


def _parse_animations(*, raw_animations: Any) -> dict[str, AnimationClipData]:
    """Parse raw animations map into typed AnimationClipData records."""
    if not isinstance(raw_animations, dict):
        return {}

    animations: dict[str, AnimationClipData] = {}
    for anim_name, anim_cfg in raw_animations.items():
        if not isinstance(anim_name, str) or not isinstance(anim_cfg, dict):
            continue
        frames = _parse_clip_frames(raw_frames=anim_cfg.get("frames", []))
        fps = float(anim_cfg.get("fps", 8.0))
        loop = bool(anim_cfg.get("loop", True))
        animations[anim_name] = AnimationClipData(
            name=anim_name,
            frames=frames,
            fps=fps,
            loop=loop,
        )
    return animations


def parse_spritesheet_manifest(*, manifest_path: Path) -> SpriteSheetManifestData | None:
    """Parse a spritesheet YAML file into SpriteSheetManifestData.

    Args:
        manifest_path: Path to the .yaml manifest file.

    Returns:
        SpriteSheetManifestData if parsing succeeds and required fields are present, else None.
    """
    if not manifest_path.is_file():
        return None

    try:
        with manifest_path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception:
        return None

    if not isinstance(data, dict):
        return None

    image_name = data.get("image")
    if not isinstance(image_name, str) or not image_name.strip():
        return None

    frame_size = _parse_frame_size(raw_size=data.get("frame_size"))
    if frame_size is None:
        return None

    return SpriteSheetManifestData(
        sprite_id=str(data.get("sprite_id", manifest_path.stem)),
        image_rel_path=image_name,
        image_abs_path=(manifest_path.parent / image_name).resolve(),
        frame_width=frame_size[0],
        frame_height=frame_size[1],
        animations=_parse_animations(raw_animations=data.get("animations")),
    )
