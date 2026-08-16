from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field, model_validator

from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon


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


class DrawingBaseModel(BaseModel):
    """Base class for all drawings/animations in the scenery."""

    id: str | None = Field(default=None, description="Unique identifier for the drawing / entity.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for drawing visibility."
    )
    model_config = {"populate_by_name": True}


class PatrolPathModel(BaseModel):
    """Path configuration for patrolling entity movement."""

    waypoints: list[Point] = Field(description="Coordinates defining the patrol path.")
    mode: Literal["pingpong", "loop"] = Field(default="pingpong", description="Patrol path completion behavior.")


class StaticImageDrawingModel(DrawingBaseModel):
    """Static image scenery object drawing."""

    draw_type: Literal["static_img_object"] = Field(default="static_img_object", alias="type")
    image: str = Field(description="Relative path to the image resource.")
    drawbox: BoundingBox = Field(description="Bounding box coordinates to draw the image inside.")
    ground_offset: int = Field(default=0, description="Y-offset added to determine the sort depth.")


class PatrollingCharacterDrawingModel(DrawingBaseModel):
    """Character/Sprite scenery object that patrols along a path."""

    draw_type: Literal["patrolling_character"] = Field(default="patrolling_character", alias="type")
    image: str = Field(description="Relative path to the character spritesheet png.")
    scale: float = Field(default=1.5, description="Visual scale factor of the character.")
    speed: float = Field(default=100.0, description="Movement speed in pixels per second.")
    patrol: PatrolPathModel = Field(description="Patrolling configuration.")
    ground_offset: int = Field(default=-10, description="Visual Y draw offset for character sorting.")
    draw_shadow: bool = Field(default=True, description="Whether to render a drop shadow.")


class PatrolMovementConfigModel(BaseModel):
    """Configuration for patrol movement pattern."""

    movement_type: Literal["patrol"] = Field(default="patrol", alias="type")
    waypoints: list[Point] = Field(description="Coordinates defining the patrol path.")
    mode: Literal["pingpong", "loop"] = Field(default="pingpong", description="Patrol path completion behavior.")
    model_config = {"populate_by_name": True}


class EllipseMovementConfigModel(BaseModel):
    """Configuration for elliptical movement pattern."""

    movement_type: Literal["ellipse"] = Field(default="ellipse", alias="type")
    center: Point = Field(description="Center coordinate of the ellipse.")
    radius_x: float = Field(description="Radius along the X axis.")
    radius_y: float = Field(description="Radius along the Y axis.")
    render_y_offset: float = Field(default=0.0, description="Visual render offset added to drawing Y coordinate.")
    render_y_offset_random: float = Field(
        default=0.0, ge=0.0, description="Maximum vertical random variation band in pixels."
    )
    y_random_max: float = Field(default=0.0, ge=0.0, description="Deprecated alias for render_y_offset_random.")
    model_config = {"populate_by_name": True}

    @property
    def effective_random_max(self) -> float:
        """Return render_y_offset_random if set, otherwise fallback to y_random_max."""
        return self.render_y_offset_random if self.render_y_offset_random > 0.0 else self.y_random_max


class StationaryMovementConfigModel(BaseModel):
    """Configuration for stationary/fixed position entities playing looped actions."""

    movement_type: Literal["stationary"] = Field(default="stationary", alias="type")
    position: Point = Field(description="Fixed coordinate where the entity is placed.")
    action: str = Field(default="run", description="Animation action name to play/loop.")
    fps: float | None = Field(default=None, description="Optional custom playback frame rate.")
    model_config = {"populate_by_name": True}


MovementConfigModel = Annotated[
    PatrolMovementConfigModel | EllipseMovementConfigModel | StationaryMovementConfigModel,
    Field(discriminator="movement_type"),
]


class PerspectiveScalingModel(BaseModel):
    """Configuration for perspective/dynamic scaling of a character based on Y position."""

    y_near: float = Field(description="Y coordinate at the near plane.")
    scale_near: float = Field(description="Scale factor at the near plane.")
    y_far: float = Field(description="Y coordinate at the far plane.")
    scale_far: float = Field(description="Scale factor at the far plane.")


class MovingCharacterDrawingModel(DrawingBaseModel):
    """Character/Sprite scenery object that moves using a configured movement pattern."""

    draw_type: Literal["moving_character"] = Field(default="moving_character", alias="type")
    image: str = Field(description="Relative path to the character spritesheet png or json.")
    scale: float = Field(default=1.5, description="Visual scale factor of the character.")
    speed: float = Field(default=100.0, description="Movement speed in pixels per second.")
    movement: MovementConfigModel = Field(description="Movement configuration pattern.")
    ground_offset: int = Field(default=-10, description="Visual Y draw offset for character sorting.")
    draw_shadow: bool = Field(default=True, description="Whether to render a drop shadow.")
    render_y_offset: float = Field(default=0.0, description="Visual render offset added to drawing Y coordinate.")
    perspective_scaling: PerspectiveScalingModel | None = Field(
        default=None, description="Optional configuration for dynamic/perspective scaling."
    )

    @property
    def effective_render_y_offset(self) -> float:
        """Return movement render_y_offset if configured (> 0.0), else character-level render_y_offset."""
        movement_offset = getattr(self.movement, "render_y_offset", 0.0)
        if movement_offset != 0.0:
            return float(movement_offset)
        return float(self.render_y_offset)


DrawingModel = Annotated[
    StaticImageDrawingModel | PatrollingCharacterDrawingModel | MovingCharacterDrawingModel,
    Field(discriminator="draw_type"),
]


class SceneryModel(BaseModel):
    """Sub-model for graphical and layer components of a scene."""

    background_image: str = Field(description="Relative path to the background layer image.")
    foreground_image: str | None = Field(
        default=None, description="Optional relative path to the foreground layer image."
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


CutsceneStepModel = Annotated[
    CutsceneStepPauseEntity
    | CutsceneStepResumeEntity
    | CutsceneStepFaceEntity
    | CutsceneStepWalkTo
    | CutsceneStepStartDialog,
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
