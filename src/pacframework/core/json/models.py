from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field, model_validator

from pacframework.core.components.drawable import drawable_registry
from pacframework.core.components.movement import movement_registry
from pacframework.core.json.registry_deserializer import create_registry_validator
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.drawings import (
    DrawingBaseModel,
    PerspectiveScalingModel,
)


class EntranceModel(BaseModel):
    """Sub-model for entrance configuration defining spawn state."""

    position: Point = Field(description="Spawn coordinates.")
    direction: Literal["left", "right", "up", "down"] | None = Field(default=None, description="Spawn direction.")
    initial_action: str | None = Field(default=None, description="Spawn action.")

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow coercion of simple coord lists [x, y] to EntranceModel."""
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"position": data}
        return data


class HotspotModel(BaseModel):
    """Pydantic model representing an interactive area (hotspot) in a scene."""

    id: str = Field(description="Unique hotspot identifier within the scene.")
    polygon: Polygon | None = Field(default=None, description="Polygon defining the clickable area.")
    target_entity_id: str | None = Field(
        default=None, description="Optional ID of a drawing or character this hotspot is relative to."
    )
    name: str | None = Field(default=None, description="Display name shown to the player on hover.")
    name_key: str | None = Field(default=None, description="Translation key for the hotspot display name.")
    walk_to: Point | None = Field(default=None, description="Position where the player walks before interacting.")
    actions: dict[str, str] = Field(description="Map of verb -> action string.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for hotspot interactivity."
    )


class PlayerSceneModel(BaseModel):
    """Sub-model for player-related settings in a scene."""

    start_point: Point | None = Field(default=None, description="Default spawn position for the player.")
    walkbox: Polygon = Field(description="Polygon defining the walkable area.")
    initial_action: str | None = Field(default="wait", description="Starting action/state of the player character.")
    entrances: dict[str, EntranceModel] | None = Field(
        default=None, description="Spawn coordinates for the player when transitioning from specific scenes."
    )
    perspective_scaling: "PerspectiveScalingModel | None" = Field(
        default=None, description="Optional configuration for dynamic/perspective scaling."
    )


class PatrolPathModel(BaseModel):
    """Path configuration for patrolling entity movement."""

    waypoints: list[Point] = Field(description="Coordinates defining the patrol path.")
    mode: Literal["pingpong", "loop"] = Field(default="pingpong", description="Patrol path completion behavior.")


MovementConfigModel = Annotated[
    BaseModel,
    create_registry_validator(movement_registry, discriminator_key="type"),
]

DrawingModel = Annotated[
    DrawingBaseModel,
    create_registry_validator(drawable_registry, discriminator_key="type"),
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
    offset_x: float = Field(default=0.0, description="Base horizontal offset in virtual pixels.")
    offset_y: float = Field(default=0.0, description="Base vertical offset in virtual pixels.")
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
    drawings: list[DrawingModel] = Field(
        default_factory=list, description="List of drawings or animations in the scene."
    )


class CutsceneStepPauseEntity(BaseModel):
    """Cutscene step to pause a moving/patrolling entity."""

    action: Literal["pause_entity"]
    entity_id: str = Field(description="ID of the entity to pause.")


class CutsceneStepResumeEntity(BaseModel):
    """Cutscene step to resume a moving/patrolling entity."""

    action: Literal["resume_entity"]
    entity_id: str = Field(description="ID of the entity to resume.")


class CutsceneStepFaceEntity(BaseModel):
    """Cutscene step to turn an entity towards a direction."""

    action: Literal["face_entity"]
    entity_id: str = Field(description="ID of the entity to turn.")
    direction: Literal["left", "right", "up", "down"] = Field(description="Target direction string.")


class CutsceneStepWalkTo(BaseModel):
    """Cutscene step to order an entity to walk to a coordinate or relative entity offset."""

    action: Literal["walk_to"]
    entity_id: str = Field(default="player", description="ID of the entity to move.")
    target: Literal["absolute", "relative_entity"] = Field(
        default="absolute", description="Whether position is absolute or relative to target_entity_id."
    )
    position: Point | None = Field(default=None, description="Absolute target position.")
    target_entity_id: str | None = Field(default=None, description="Target entity ID for relative movement.")
    offset: Point | None = Field(default=None, description="Relative offset from target entity.")


class CutsceneStepStartDialog(BaseModel):
    """Cutscene step to trigger a dialogue line or Ink knot."""

    action: Literal["start_dialog"]
    dialog: str = Field(description="Dialogue text or 'ink:knot_name'.")
    speaker: str | None = Field(default=None, description="Optional speaker name for the dialogue.")


class CutsceneStepCameraZoom(BaseModel):
    """Cutscene step to smoothly zoom the camera onto an entity or factor."""

    action: Literal["camera_zoom"]
    zoom: float = Field(default=1.5, gt=0, description="Target camera zoom level.")
    duration: float = Field(default=1.0, ge=0, description="Zoom interpolation duration in seconds.")
    target_entity_id: str | None = Field(default=None, description="Optional entity ID to focus the camera on.")


class CutsceneStepCameraReset(BaseModel):
    """Cutscene step to reset camera zoom back to 1.0."""

    action: Literal["camera_reset"]
    duration: float = Field(default=0.8, ge=0, description="Reset interpolation duration in seconds.")


CutsceneStepModel = Annotated[
    CutsceneStepPauseEntity
    | CutsceneStepResumeEntity
    | CutsceneStepFaceEntity
    | CutsceneStepWalkTo
    | CutsceneStepStartDialog
    | CutsceneStepCameraZoom
    | CutsceneStepCameraReset,
    Field(discriminator="action"),
]


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    player: PlayerSceneModel = Field(description="Player scene configuration.")
    scenery: SceneryModel = Field(description="Scenery configuration including background/foreground images.")
    bgm: str | None = Field(default=None, description="Optional relative path to background music file.")
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
    cutscenes: dict[str, list[CutsceneStepModel]] = Field(
        default_factory=dict, description="Dictionary of named cutscenes."
    )
    initial_cutscene: str | None = Field(default=None, description="Optional cutscene ID to play upon entering scene.")


__all__ = [
    "CutsceneStepCameraReset",
    "CutsceneStepCameraZoom",
    "CutsceneStepFaceEntity",
    "CutsceneStepModel",
    "CutsceneStepPauseEntity",
    "CutsceneStepResumeEntity",
    "CutsceneStepStartDialog",
    "CutsceneStepWalkTo",
    "DrawingBaseModel",
    "DrawingModel",
    "EntranceModel",
    "HotspotModel",
    "MovementConfigModel",
    "PatrolPathModel",
    "PerspectiveScalingModel",
    "PlayerSceneModel",
    "SceneModel",
    "SceneryLayerModel",
    "SceneryModel",
    "WorldBoundsModel",
]
