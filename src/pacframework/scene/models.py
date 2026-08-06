"""Pydantic models for scene definitions."""

from typing import Any

from pydantic import BaseModel, Field

from pacframework.navigation.geometry import Point, Polygon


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


class SceneryModel(BaseModel):
    """Sub-model for graphical and layer components of a scene."""

    background_image: str = Field(description="Relative path to the background layer image.")
    foreground_image: str | None = Field(
        default=None, description="Optional relative path to the foreground layer image."
    )
    drawing: list[Any] = Field(default_factory=list, description="List of drawings or animations in the scene.")


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    player: PlayerSceneModel = Field(description="Player scene configuration.")
    scenery: SceneryModel = Field(description="Scenery configuration including background/foreground images.")
    bgm: str | None = Field(default=None, description="Optional relative path to background music file.")
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
