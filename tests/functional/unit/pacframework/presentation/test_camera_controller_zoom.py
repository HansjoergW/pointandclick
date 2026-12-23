"""Functional tests for camera zoom effects, cutscene steps, and narrative events."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepModel,
)
from pacframework.core.navigation.geometry import Dimension
from pacframework.core.scene.entities import Entity
from pacframework.presentation.camera_controller import CameraController


class DummyEntity(Entity):
    def __init__(self, x: float, y: float) -> None:
        super().__init__()
        self.x = x
        self.y = y


class DummyEntityResolver:
    def __init__(self) -> None:
        self.entities: dict[str, DummyEntity] = {
            "player": DummyEntity(640, 360),
            "guard": DummyEntity(1200, 360),
        }

    def get_entity(self, *, entity_id: str) -> Entity | None:
        return self.entities.get(entity_id)

    def get_active_walkboxes(self):
        return []


class TestCameraZoomEffects:
    """Test suite verifying camera zooming in CameraController, CutsceneRunner, and Ink events."""

    def test_cutscene_step_camera_zoom_and_reset(self):
        cam = CameraController(
            viewport_size=Dimension(width=1280, height=720),
            world_size=Dimension(width=3840, height=720),
        )
        resolver = DummyEntityResolver()

        runner = CutsceneRunner(
            entity_resolver=resolver,
            event_bus=EventBus(),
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

        runner.start_cutscene(cutscene_id="zoom_demo", steps=steps)

        # Step 1 (camera_zoom) immediately advanced to Step 2 (camera_reset),
        # so camera_resolver received zoom_to(2.0, duration=0.5) then reset_zoom(duration=0.5)
        # and restored target to player
        assert cam._target == resolver.entities["player"]
        # Update camera interpolation to complete reset
        cam.update(dt=0.6)
        assert cam.get_zoom() == 1.0
        assert not runner.is_active()

    def test_cutscene_step_camera_zoom_without_camera_resolver(self):
        resolver = DummyEntityResolver()
        runner = CutsceneRunner(
            entity_resolver=resolver,
            event_bus=EventBus(),
            camera_resolver=None,
        )
        steps: list[CutsceneStepModel] = [
            CutsceneStepCameraZoom(action="camera_zoom", zoom=1.5, duration=0.2),
            CutsceneStepCameraReset(action="camera_reset", duration=0.2),
        ]
        runner.start_cutscene(cutscene_id="no_cam", steps=steps)
        assert not runner.is_active()

    def test_ink_camera_events_in_gameplay_view(self):
        from pacframework.presentation.views.gameplay_view import PACGameplayView

        view = PACGameplayView.__new__(PACGameplayView)
        mock_context = MagicMock()
        mock_context.loc = None
        mock_context.inventory = MagicMock()
        mock_context.ink_runner = MagicMock()
        mock_context.ink_event_registry = None
        view.context = mock_context
        view.loc = None
        view.dialog_ui = MagicMock()
        view.inventory = mock_context.inventory
        view.ink_runner = mock_context.ink_runner
        view.ink_event_registry = None
        view.scene_manager = DummyEntityResolver()

        view.player = view.scene_manager.get_entity(entity_id="player")
        cam = CameraController(
            viewport_size=Dimension(width=1280, height=720),
            world_size=Dimension(width=3840, height=720),
        )
        view.camera_controller = cam
        from pacframework.core.events import CameraResetRequestedEvent, CameraZoomRequestedEvent
        from pacframework.core.events.bus import EventBus
        from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator

        event_bus = EventBus()
        view.event_bus = event_bus
        mock_context.event_bus = event_bus
        dialog_ui = MagicMock()
        view.narrative_coordinator = NarrativeCoordinator(
            context=view.context, event_bus=event_bus, dialog_ui=dialog_ui
        )

        # Subscribe view camera handlers to event_bus
        event_bus.subscribe(event_type=CameraZoomRequestedEvent, handler=view._handle_camera_zoom)
        event_bus.subscribe(event_type=CameraResetRequestedEvent, handler=view._handle_camera_reset)

        # Mock evaluate_knot returning CAMERA_ZOOM event
        view.ink_runner.evaluate_knot.return_value = (
            "Look closer!",
            [("CAMERA_ZOOM", "1.8, 0.5, guard")],
        )

        view.narrative_coordinator.trigger_dialog_or_knot(dialog_payload="ink:look_at_guard")

        assert cam._target == view.scene_manager.get_entity(entity_id="guard")
        cam.update(dt=0.6)
        assert cam.get_zoom() == pytest.approx(1.8)

        # Mock CAMERA_RESET event
        view.ink_runner.evaluate_knot.return_value = (
            "All clear.",
            [("CAMERA_RESET", "0.5")],
        )
        view.narrative_coordinator.trigger_dialog_or_knot(dialog_payload="ink:reset_view")
        cam.update(dt=0.6)
        assert cam.get_zoom() == pytest.approx(1.0)
        assert cam._target == view.player

    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-004-C-002", hash="08d64")
    def test_camera_events_via_event_bus(self):
        from pacframework.core.events import (
            CameraResetRequestedEvent,
            CameraZoomRequestedEvent,
        )
        from pacframework.core.events.bus import EventBus
        from pacframework.presentation.views.gameplay_view import PACGameplayView

        event_bus = EventBus()
        cam = CameraController(
            viewport_size=Dimension(width=1280, height=720),
            world_size=Dimension(width=3840, height=720),
        )
        resolver = DummyEntityResolver()
        player = resolver.get_entity(entity_id="player")
        guard = resolver.get_entity(entity_id="guard")
        cam.set_target(target=player)

        view = PACGameplayView.__new__(PACGameplayView)
        view.camera_controller = cam
        view.scene_manager = resolver
        view.player = player
        view.event_bus = event_bus
        view.input_action_registry = MagicMock()
        view._subscribe_event_bus()

        # 1. Publish CameraZoomRequestedEvent
        event_bus.publish(event=CameraZoomRequestedEvent(target_zoom=2.5, duration=0.4, target_entity_id="guard"))
        assert cam._target == guard
        cam.update(dt=0.5)
        assert cam.get_zoom() == pytest.approx(2.5)

        # 2. Publish CameraResetRequestedEvent
        event_bus.publish(event=CameraResetRequestedEvent(duration=0.3))
        assert cam._target == player
        cam.update(dt=0.4)
        assert cam.get_zoom() == pytest.approx(1.0)
