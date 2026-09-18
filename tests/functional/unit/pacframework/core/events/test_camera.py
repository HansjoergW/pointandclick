"""Unit tests for camera events."""

from pacframework.core.events import camera
from pacframework.core.events.camera import CameraResetRequestedEvent, CameraZoomRequestedEvent


def test_camera_events_instantiation() -> None:
    zoom = CameraZoomRequestedEvent(target_zoom=2.0, duration=1.0, target_entity_id="player")
    assert zoom.target_zoom == 2.0
    assert zoom.duration == 1.0
    assert zoom.target_entity_id == "player"

    reset = CameraResetRequestedEvent(duration=0.5)
    assert reset.duration == 0.5
    assert camera is not None
