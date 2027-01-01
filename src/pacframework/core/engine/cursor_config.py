"""Cursor appearance and hover tooltip configuration models."""

from typing import Literal

from pydantic import BaseModel, Field

CursorAssetKey = Literal["default", "walk", "look", "use", "talk", "exit"]


class CursorAssetConfig(BaseModel):
    """Configuration for a single custom cursor image asset and its hotspot pivot."""

    image: str = Field(min_length=1, description="Relative path to cursor image under assets_dir.")
    pivot_offset: tuple[int, int] = Field(
        default=(0, 0),
        description="Integer pixel offset (x, y) from top-left of cursor image to click hotspot.",
    )


class CursorConfig(BaseModel):
    """Configuration for the context-aware hover cursor and world tooltip overlay."""

    enabled: bool = Field(default=True, description="Whether the custom context-aware cursor overlay is enabled.")
    show_hover_tooltip: bool = Field(
        default=True, description="Whether the floating hotspot hover tooltip is displayed."
    )
    show_verb_hints: bool = Field(
        default=True, description="Whether compact LMB/RMB verb hints are shown inside the hover tooltip."
    )
    assets: dict[CursorAssetKey, CursorAssetConfig] = Field(
        default_factory=dict,
        description="Optional per-verb custom cursor image assets overriding programmatic vector fallbacks.",
    )


__all__ = ["CursorAssetConfig", "CursorAssetKey", "CursorConfig"]
