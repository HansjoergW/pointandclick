"""Base drawing data models for scenes and scenery."""

from pydantic import BaseModel, Field


class DrawingBaseModel(BaseModel):
    """Base class for all drawings/animations in the scenery."""

    id: str | None = Field(default=None, description="Unique identifier for the drawing / entity.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for drawing visibility."
    )
    model_config = {"populate_by_name": True}


class PerspectiveScalingModel(BaseModel):
    """Configuration for perspective/dynamic scaling of a character based on Y position."""

    y_near: float = Field(description="Y coordinate at the near plane.")
    scale_near: float = Field(description="Scale factor at the near plane.")
    y_far: float = Field(description="Y coordinate at the far plane.")
    scale_far: float = Field(description="Scale factor at the far plane.")
