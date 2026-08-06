from typing import Annotated, Literal

from pydantic import BaseModel, Field

from pacframework.navigation.geometry import BoundingBox, Point, Polygon


class HotspotModel(BaseModel):
    """Pydantic model representing an interactive area (hotspot) in a scene."""

    id: str = Field(description="Unique hotspot identifier within the scene.")
    polygon: Polygon = Field(description="Polygon defining the clickable area.")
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

    model_config = {"populate_by_name": True}

    draw_type: Literal["static_img_object"] = Field(alias="type", description="Drawing type identifier.")

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the drawing's bottom/ground anchor point."""
        raise NotImplementedError("Subclasses must implement get_ground_pivot")


class StaticImageDrawingModel(DrawingBaseModel):
    """Static image scenery object drawing."""

    draw_type: Literal["static_img_object"] = Field(default="static_img_object", alias="type")
    image: str = Field(description="Relative path to the image resource.")
    drawbox: BoundingBox = Field(description="Bounding box coordinates to draw the image inside.")
    ground_offset: int = Field(default=0, description="Y-offset added to determine the sort depth.")

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the drawing's bottom anchor point plus ground offset."""
        return self.drawbox.bottom_left.y + self.ground_offset


DrawingModel = Annotated[StaticImageDrawingModel, Field(discriminator="draw_type")]


class SceneryModel(BaseModel):
    """Sub-model for graphical and layer components of a scene."""

    background_image: str = Field(description="Relative path to the background layer image.")
    foreground_image: str | None = Field(
        default=None, description="Optional relative path to the foreground layer image."
    )
    drawing: list[DrawingModel] = Field(
        default_factory=list, description="List of drawings or animations in the scene."
    )


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    player: PlayerSceneModel = Field(description="Player scene configuration.")
    scenery: SceneryModel = Field(description="Scenery configuration including background/foreground images.")
    bgm: str | None = Field(default=None, description="Optional relative path to background music file.")
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
