"""Camera and viewport related event definitions."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class CameraZoomRequestedEvent:
    """Request zooming camera smoothly towards target_zoom factor with optional target tracking."""

    target_zoom: float = 1.5
    duration: float = 1.0
    target_entity_id: str | None = None


@dataclass(frozen=True, kw_only=True)
class CameraResetRequestedEvent:
    """Request resetting camera zoom and tracking target back to default player tracking."""

    duration: float = 0.8
