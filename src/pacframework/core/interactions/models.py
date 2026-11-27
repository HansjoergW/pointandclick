"""Data models for interactions, hotspots, and scene entrances."""

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


class EntranceModel(BaseModel):
    """Sub-model for entrance configuration defining spawn state."""

    position: PixelPoint = Field(description="Spawn coordinates.")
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
    polygon: PixelPolygon | None = Field(default=None, description="Polygon defining the clickable area.")
    target_entity_id: str | None = Field(
        default=None, description="Optional ID of a drawing or character this hotspot is relative to."
    )
    name: str | None = Field(default=None, description="Display name shown to the player on hover.")
    name_key: str | None = Field(default=None, description="Translation key for the hotspot display name.")
    walk_to: PixelPoint | None = Field(default=None, description="Position where the player walks before interacting.")
    actions: dict[str, str] = Field(description="Map of verb -> action string.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for hotspot interactivity."
    )
    enabled: bool = Field(default=True, description="Whether this hotspot is active for interaction.")


class EmbeddedHotspotModel(BaseModel):
    """Pydantic model representing an embedded interaction/hotspot on a scenery drawing."""

    id: str | None = Field(default=None, description="Optional explicit hotspot identifier; defaults to drawing ID.")
    polygon: PixelPolygon | None = Field(
        default=None, description="Optional explicit polygon; defaults to entity bounding box."
    )
    name: str | None = Field(default=None, description="Display name shown to the player on hover.")
    name_key: str | None = Field(default=None, description="Translation key for the hotspot display name.")
    walk_to: PixelPoint | None = Field(default=None, description="Position where the player walks before interacting.")
    actions: dict[str, str] = Field(description="Map of verb -> action string.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition overriding drawing visibility."
    )
    enabled: bool = Field(default=True, description="Whether this hotspot is active for interaction.")

    def to_hotspot_model(self, *, default_id: str, default_visible_if: str | None = None) -> HotspotModel:
        """Convert this embedded definition to a canonical HotspotModel.

        Args:
            default_id: Fallback identifier used when embedded ID is not explicitly set.
            default_visible_if: Optional fallback Ink condition from parent entity.

        Returns:
            Canonical HotspotModel with resolved ID and binding.
        """
        return HotspotModel(
            id=self.id or default_id,
            polygon=self.polygon,
            target_entity_id=default_id,
            name=self.name,
            name_key=self.name_key,
            walk_to=self.walk_to,
            actions=self.actions,
            visible_if=self.visible_if if self.visible_if is not None else default_visible_if,
            enabled=self.enabled,
        )


__all__ = ["EmbeddedHotspotModel", "EntranceModel", "HotspotModel"]
