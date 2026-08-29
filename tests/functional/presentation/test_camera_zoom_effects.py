"""Functional tests for camera zoom effects, cutscene steps, and narrative events."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepModel,
)
from pacframework.presentation.camera_controller import CameraController


class DummyEntity:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y


class DummyEntityResolver:
    def __init__(self) -> None:
        self.entities: dict[str, DummyEntity] = {
            "player": DummyEntity(640, 360),
            "guard": DummyEntity(1200, 360),
        }

    def get_entity(self, entity_id: str):
        return self.entities.get(entity_id)

    def get_walkbox(self):
        return None


class TestCameraZoomEffects:
    """Test suite verifying camera zooming in CameraController, CutsceneRunner, and Ink events."""

    def test_cutscene_step_camera_zoom_and_reset(self):
        cam = CameraController(
            viewport_width=1280,
            viewport_height=720,
            world_width=3840,
            world_height=720,
        )
        resolver = DummyEntityResolver()

        runner = CutsceneRunner(
            entity_resolver=resolver,
            camera_resolver=cam,
        )

        steps: list[CutsceneStepModel] = [
            CutsceneStepCameraZoom(
                action="camera_zoom",
                zoom=2.0,
                duration=0.5,
                target_entity_id="guard",
            ),
            CutsceneStepCameraReset(
                action="camera_reset",
                duration=0.5,
            ),
        ]

        runner.start_cutscene("zoom_demo", steps)

        # Step 1 (camera_zoom) immediately advanced to Step 2 (camera_reset),
        # so camera_resolver received zoom_to(2.0, duration=0.5) then reset_zoom(duration=0.5)
        assert cam._target == resolver.entities["guard"]
        # Update camera interpolation to complete reset
        cam.update(0.6)
        assert cam.get_zoom() == 1.0
        assert not runner.is_active()

    def test_cutscene_step_camera_zoom_without_camera_resolver(self):
        resolver = DummyEntityResolver()
        runner = CutsceneRunner(
            entity_resolver=resolver,
            camera_resolver=None,
        )
        steps: list[CutsceneStepModel] = [
            CutsceneStepCameraZoom(action="camera_zoom", zoom=1.5, duration=0.2),
            CutsceneStepCameraReset(action="camera_reset", duration=0.2),
        ]
        runner.start_cutscene("no_cam", steps)
        assert not runner.is_active()

    def test_ink_camera_events_in_gameplay_view(self):
        from pacframework.presentation.views.gameplay_view import PACGameplayView

        view = PACGameplayView.__new__(PACGameplayView)
        view.loc = None
        view.dialog_ui = MagicMock()
        view.inventory = MagicMock()
        view.ink_runner = MagicMock()
        view.scene_manager = DummyEntityResolver()

        cam = CameraController(
            viewport_width=1280,
            viewport_height=720,
            world_width=3840,
            world_height=720,
        )
        view.camera_controller = cam

        # Mock evaluate_knot returning CAMERA_ZOOM event
        view.ink_runner.evaluate_knot.return_value = (
            "Look closer!",
            [("CAMERA_ZOOM", "1.8, 0.5, guard")],
        )

        view.trigger_dialog_or_knot("ink:look_at_guard")

        assert cam._target == view.scene_manager.get_entity("guard")
        cam.update(0.6)
        assert cam.get_zoom() == pytest.approx(1.8)

        # Mock CAMERA_RESET event
        view.ink_runner.evaluate_knot.return_value = (
            "All clear.",
            [("CAMERA_RESET", "0.5")],
        )
        view.trigger_dialog_or_knot("ink:reset_view")
        cam.update(0.6)
        assert cam.get_zoom() == pytest.approx(1.0)
