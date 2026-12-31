"""Data models for scenes, scenery layers, and scene world bounds."""

from typing import Annotated

from pydantic import BaseModel, Field, model_validator

from pacframework.core.audio.models import AudioEmitterModel
from pacframework.core.interactions.models import EntranceModel, HotspotModel
from pacframework.core.json.registry_deserializer import create_registry_validator
from pacframework.core.narrative.cutscenes.models import CutsceneStepModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.scene.drawings import (
    DrawingBaseModel,
    PerspectiveScalingModel,
)

DrawingModel = Annotated[
    DrawingBaseModel,
    create_registry_validator(registry=drawable_registry, discriminator_key="type"),
]


class WorldBoundsModel(BaseModel):
    """Configuration for world boundaries (dimensions) of a scene."""

    width: int = Field(gt=0, description="Total width of the world scene in virtual design pixels.")
    height: int = Field(gt=0, description="Total height of the world scene in virtual design pixels.")


class SceneryLayerModel(BaseModel):
    """Sub-model for parallax and graphic scene layers."""

    id: str = Field(description="Unique layer identifier.")
    image: str = Field(description="Relative path to layer texture image.")
    z_index: int = Field(default=-10, description="Depth index (<0 behind gameplay, >0 in front).")
    scroll_factor_x: float = Field(default=1.0, description="Horizontal scroll factor multiplier.")
    scroll_factor_y: float = Field(default=1.0, description="Vertical scroll factor multiplier.")
    repeat_x: bool = Field(default=False, description="Whether to horizontally tile the texture.")
    repeat_y: bool = Field(default=False, description="Whether to vertically tile the texture.")
    offset_x: int = Field(default=0, description="Base horizontal offset in virtual pixels.")
    offset_y: int = Field(default=0, description="Base vertical offset in virtual pixels.")
    scale_x: float = Field(
        default=1.0,
        gt=0.0,
        description="Horizontal scale multiplier applied on top of world-height-fitted layer width.",
    )
    scale_y: float = Field(
        default=1.0,
        gt=0.0,
        description="Vertical scale multiplier applied on top of world-height-fitted layer height.",
    )
    visible_if: str | None = Field(default=None, description="Optional condition variable controlling visibility.")


class SceneryModel(BaseModel):
    """Sub-model for graphical and layer components of a scene."""

    background_image: str | None = Field(default=None, description="Relative path to the background layer image.")
    foreground_image: str | None = Field(
        default=None, description="Optional relative path to the foreground layer image."
    )
    layers: list[SceneryLayerModel] = Field(
        default_factory=list, description="List of multi-layer parallax backgrounds/foregrounds."
    )
    world_bounds: WorldBoundsModel | None = Field(
        default=None,
        description="Optional explicit world boundary dimensions (width x height).",
    )
    perspective_scaling: PerspectiveScalingModel | None = Field(
        default=None,
        description="Optional global scene-level perspective scaling inherited by Player and moving/animated drawings.",
    )
    drawings: list[DrawingModel] = Field(
        default_factory=list, description="List of drawings or animations in the scene."
    )


class WalkboxModel(BaseModel):
    """Named walkable polygon with optional narrative condition gating."""

    id: str = Field(description="Unique non-empty identifier for the walkbox within a scene.")
    polygon: PixelPolygon = Field(description="Polygon defining the walkable area in integer virtual pixels.")
    enabled_if: str | None = Field(
        default=None,
        description="Optional Ink condition variable expression enabling or disabling this walkbox at runtime.",
    )

    @model_validator(mode="after")
    def _normalize_fields(self) -> "WalkboxModel":
        """Trim whitespace on id/enabled_if, rejecting empty ids and normalizing blank conditions to None."""
        trimmed_id = self.id.strip()
        if not trimmed_id:
            raise ValueError("Walkbox id must be a non-empty string.")
        self.id = trimmed_id
        if self.enabled_if is not None:
            trimmed_cond = self.enabled_if.strip()
            self.enabled_if = trimmed_cond if trimmed_cond else None
        return self


class PlayerSceneModel(BaseModel):
    """Sub-model for player-related settings in a scene."""

    start_point: PixelPoint | None = Field(default=None, description="Default spawn position for the player.")
    walkboxes: list[WalkboxModel] = Field(
        min_length=1,
        description="List of one or more named walkbox polygons defining the scene's walkable area.",
    )
    initial_action: str | None = Field(default="wait", description="Starting action/state of the player character.")
    entrances: dict[str, EntranceModel] | None = Field(
        default=None, description="Spawn coordinates for the player when transitioning from specific scenes."
    )
    perspective_scaling: PerspectiveScalingModel | None = Field(
        default=None, description="Optional configuration for dynamic/perspective scaling."
    )
    is_inheriting_perspective: bool = Field(
        default=True,
        description="Whether to inherit scene.scenery.perspective_scaling when player perspective_scaling is unset.",
    )
    draw_shadow: bool | None = Field(
        default=None,
        description="Optional per-scene override for player ground drop shadow; None inherits from manifest defaults.",
    )
    anchor_offset_y: int | None = Field(
        default=None,
        description="Optional per-scene override for vertical pixels from frame bottom to feet; None inherits.",
    )
    elevation: int | None = Field(
        default=None,
        description="Optional per-scene override for height in virtual pixels above ground; None inherits.",
    )

    @model_validator(mode="after")
    def _validate_unique_walkbox_ids(self) -> "PlayerSceneModel":
        """Ensure all walkbox IDs within player.walkboxes are unique."""
        seen: set[str] = set()
        for wb in self.walkboxes:
            if wb.id in seen:
                raise ValueError(f"Duplicate walkbox id '{wb.id}' in player.walkboxes.")
            seen.add(wb.id)
        return self


class SceneAudioTrackModel(BaseModel):
    """Sub-model for an audio track (music or ambience) in a scene."""

    file: str = Field(description="Relative path to audio file.")
    volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Base track volume multiplier.")
    loop: bool = Field(default=True, description="Whether the track loops.")
    fade_in_sec: float = Field(default=0.0, ge=0.0, description="Fade-in duration in seconds.")
    fade_out_sec: float = Field(default=0.0, ge=0.0, description="Fade-out duration in seconds.")


class SceneAudioConfig(BaseModel):
    """Configuration for scene audio tracks."""

    music: SceneAudioTrackModel | str | None = Field(
        default=None, description="Music track definition or simple path string."
    )
    ambience: SceneAudioTrackModel | str | None = Field(
        default=None, description="Ambience track definition or simple path string."
    )
    emitters: list[AudioEmitterModel] = Field(
        default_factory=list, description="List of declarative positional audio emitters in this scene."
    )


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    player: PlayerSceneModel = Field(description="Player scene configuration.")
    scenery: SceneryModel = Field(description="Scenery configuration including background/foreground images.")
    bgm: str | None = Field(default=None, description="Optional relative path to background music file (legacy).")
    audio: SceneAudioConfig | None = Field(
        default=None, description="Declarative audio configuration (music and ambience)."
    )
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
    cutscenes: dict[str, list[CutsceneStepModel]] = Field(
        default_factory=dict, description="Dictionary of named cutscenes."
    )
    initial_cutscene: str | None = Field(default=None, description="Optional cutscene ID to play upon entering scene.")


__all__ = [
    "DrawingModel",
    "PlayerSceneModel",
    "SceneAudioConfig",
    "SceneAudioTrackModel",
    "SceneModel",
    "SceneryLayerModel",
    "SceneryModel",
    "WalkboxModel",
    "WorldBoundsModel",
]
