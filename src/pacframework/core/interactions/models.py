"""Data models for interactions, hotspots, and scene entrances."""

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from pacframework.core.navigation.geometry import Point, Polygon


class EntranceModel(BaseModel):
    """Sub-model for entrance configuration defining spawn state."""

    position: Point = Field(description="Spawn coordinates.")
    direction: Literal["left", "right", "up", "down"] | None = Field(default=None, description="Spawn direction.")
    initial_action: str | None = Field(default=None, description="Spawn action.")

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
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
    enabled: bool = Field(default=True, description="Whether this hotspot is active for interaction.")


__all__ = ["EntranceModel", "HotspotModel"]
