"""Pydantic data models for sprite-sheet animation manifests."""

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


__all__ = ["AnimationConfigModel", "FrameSizeModel", "SpriteManifestModel"]
