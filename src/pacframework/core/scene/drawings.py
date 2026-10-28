"""Base drawing data models for scenes and scenery."""

from pydantic import BaseModel, Field

from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.geometry import BoundingBox


class DrawingBaseModel(BaseModel):
    """Base class for all drawings/animations in the scenery."""

    id: str | None = Field(default=None, description="Unique identifier for the drawing / entity.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for drawing visibility."
    )
    blocks_movement: bool = Field(
        default=False, description="Whether this scenery drawing acts as a pathfinding obstacle."
    )
    obstacle_depth_y: float = Field(
        default=6.0, description="Vertical depth (+/- depth_y / 2) of the blocking footprint around ground pivot."
    )
    obstacle_width: float | None = Field(
        default=None, description="Optional explicit width of the blocking footprint. Defaults to drawbox/entity width."
    )
    drawbox: BoundingBox | None = Field(
        default=None, description="Optional bounding box coordinates for static drawings."
    )
    ground_offset: int = Field(
        default=0, description="Visual Y draw offset added to determine the depth/sorting pivot."
    )
    hotspot: EmbeddedHotspotModel | None = Field(
        default=None, description="Optional embedded interaction/hotspot configuration for this drawing."
    )
    model_config = {"populate_by_name": True}


class PerspectiveScalingModel(BaseModel):
    """Configuration for perspective/dynamic scaling of a character based on Y position."""

    y_near: float = Field(description="Y coordinate at the near plane.")
    scale_near: float = Field(description="Scale factor at the near plane.")
    y_far: float = Field(description="Y coordinate at the far plane.")
    scale_far: float = Field(description="Scale factor at the far plane.")
