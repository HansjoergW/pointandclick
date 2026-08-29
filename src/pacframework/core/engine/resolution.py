"""Resolution and aspect ratio configuration model."""

from pydantic import BaseModel, Field


class ResolutionConfig(BaseModel):
    """Configuration for virtual game resolution and scaling."""

    virtual_width: int = Field(default=1280, ge=1, description="Target virtual resolution width in pixels.")
    virtual_height: int = Field(default=720, ge=1, description="Target virtual resolution height in pixels.")
    pixel_perfect_filter: bool = Field(default=True, description="Whether to apply pixel-perfect texture filtering.")
