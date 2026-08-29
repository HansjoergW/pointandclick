"""Window and display configuration model."""

from pydantic import BaseModel, Field


class WindowConfig(BaseModel):
    """Configuration for application window settings."""

    width: int = Field(default=1280, ge=1, description="Initial window width in pixels.")
    height: int = Field(default=720, ge=1, description="Initial window height in pixels.")
    title: str = Field(default="Point & Click Adventure", description="Window title.")
    fullscreen: bool = Field(default=False, description="Whether to start in fullscreen mode.")
