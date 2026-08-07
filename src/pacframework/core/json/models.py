from typing import Annotated, Literal

from pydantic import BaseModel, Field

from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon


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


class PlayerSceneModel(BaseModel):
    """Sub-model for player-related settings in a scene."""

    start_point: Point | None = Field(default=None, description="Default spawn position for the player.")
    walkbox: Polygon = Field(description="Polygon defining the walkable area.")
    initial_action: str | None = Field(default="wait", description="Starting action/state of the player character.")


class DrawingBaseModel(BaseModel):
    """Base class for all drawings/animations in the scenery."""

    id: str | None = Field(default=None, description="Unique identifier for the drawing / entity.")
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


DrawingModel = Annotated[
    StaticImageDrawingModel | PatrollingCharacterDrawingModel,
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


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    player: PlayerSceneModel = Field(description="Player scene configuration.")
    scenery: SceneryModel = Field(description="Scenery configuration including background/foreground images.")
    bgm: str | None = Field(default=None, description="Optional relative path to background music file.")
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
