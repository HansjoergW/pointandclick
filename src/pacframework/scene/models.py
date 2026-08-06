"""Pydantic models for scene definitions."""

from pydantic import BaseModel, Field


class HotspotModel(BaseModel):
    """Pydantic model representing an interactive area (hotspot) in a scene."""

    id: str = Field(description="Unique hotspot identifier within the scene.")
    polygon: list[tuple[int, int]] = Field(description="Polygon defining the clickable area as [x, y] pairs.")
    name: str | None = Field(default=None, description="Display name shown to the player on hover.")
    walk_to: tuple[int, int] | None = Field(
        default=None, description="Position [x, y] where the player walks before interacting."
    )
    actions: dict[str, str] = Field(description="Map of verb -> action string.")


class SceneModel(BaseModel):
    """Pydantic model representing a full game scene."""

    id: str = Field(description="Unique identifier for the scene (e.g. 'room_street').")
    background_image: str = Field(description="Relative path to the background layer image.")
    foreground_image: str | None = Field(
        default=None, description="Optional relative path to the foreground layer image."
    )
    bgm: str | None = Field(default=None, description="Optional relative path to background music file.")
    walkbox: list[tuple[int, int]] = Field(description="Polygon defining the walkable area.")
    hotspots: list[HotspotModel] = Field(description="List of interactive areas on the scene.")
    player_start: tuple[int, int] | None = Field(default=None, description="Default spawn position for the player.")
