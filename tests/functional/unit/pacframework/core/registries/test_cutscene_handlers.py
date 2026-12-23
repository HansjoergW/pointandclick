"""Unit tests for built-in cutscene step handlers."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepPlayAnimation,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.geometry import Direction, Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.registries.cutscene import (
    CameraResolver,
    EntityResolver,
)
from pacframework.core.registries.cutscene_handlers import (
    handle_camera_reset,
    handle_camera_zoom,
    handle_face_entity,
    handle_parallel,
    handle_pause_entity,
    handle_play_animation,
    handle_resume_entity,
    handle_return_to_origin,
    handle_sequential,
    handle_start_dialog,
    handle_wait,
    handle_walk_to,
)
from pacframework.core.scene.entities import MovingEntity


class DummyContext:
    """Mock context implementing CutsceneContext protocol."""

    def __init__(
        self, *, entity_resolver: EntityResolver | None = None, camera_resolver: CameraResolver | None = None
    ) -> None:
        self._entity_resolver = entity_resolver or MagicMock(spec=EntityResolver)
        self._camera_resolver = camera_resolver
        self.dialogs: list[tuple[str, str | None]] = []
        self._is_dialog_active: bool = False
        self._entity_origins: dict[str, Point] = {}
        self.elapsed_time: float = 0.0

    @property
    def entity_resolver(self) -> EntityResolver:
        return self._entity_resolver

    @property
    def camera_resolver(self) -> CameraResolver | None:
        return self._camera_resolver

    @property
    def entity_origins(self) -> dict[str, Point]:
        return self._entity_origins

    def trigger_dialog(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        self.dialogs.append((dialog_payload, speaker_name))
        self._is_dialog_active = True

    def is_dialog_active(self) -> bool:
        return self._is_dialog_active

    def notify_step_finished(self) -> None:
        pass


def test_handle_pause_and_resume_entity() -> None:
    """Verifies pause and resume handlers manipulate controller stack and paused flag."""
    entity = MovingEntity(position=Point(x=10, y=10))
    resolver = MagicMock(spec=EntityResolver)
    resolver.get_entity.return_value = entity
    context = DummyContext(entity_resolver=resolver)

    # Pause
    res_pause = handle_pause_entity(
        step=CutsceneStepPauseEntity(action="pause_entity", entity_id="hero"), context=context
    )
    assert res_pause.is_complete is True
    assert entity.paused is True

    # Resume
    res_resume = handle_resume_entity(
        step=CutsceneStepResumeEntity(action="resume_entity", entity_id="hero"), context=context
    )
    assert res_resume.is_complete is True
    assert entity.paused is False


def test_handle_face_entity() -> None:
    """Verifies face_entity sets cardinal direction."""
    entity = MovingEntity(position=Point(x=10, y=10))
    resolver = MagicMock(spec=EntityResolver)
    resolver.get_entity.return_value = entity
    context = DummyContext(entity_resolver=resolver)

    res = handle_face_entity(
        step=CutsceneStepFaceEntity(action="face_entity", entity_id="hero", direction="up"), context=context
    )
    assert res.is_complete is True
    assert entity.current_direction == Direction.NORTH


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-002", hash="26275")
def test_handle_walk_to_and_return_to_origin() -> None:
    """Verifies walk_to stores origin and orders entity destination navigation."""
    entity = MovingEntity(position=Point(x=50, y=50))
    resolver = MagicMock(spec=EntityResolver)
    resolver.get_entity.return_value = entity
    resolver.get_active_walkboxes.return_value = None
    context = DummyContext(entity_resolver=resolver)

    step_walk = CutsceneStepWalkTo(
        action="walk_to", entity_id="hero", position=PixelPoint(x=120, y=50), store_origin=True
    )
    res_walk = handle_walk_to(step=step_walk, context=context)
    assert res_walk.is_complete is False
    assert context.entity_origins["hero"] == Point(x=50, y=50)

    step_return = CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="hero")
    res_return = handle_return_to_origin(step=step_return, context=context)
    assert res_return.is_complete is False


def test_handle_dialog() -> None:
    """Verifies start_dialog delegates to trigger_dialog and sets wait condition."""
    context = DummyContext()
    context._is_dialog_active = False

    res = handle_start_dialog(
        step=CutsceneStepStartDialog(action="start_dialog", dialog="Hello world", speaker="Guide"),
        context=context,
    )
    assert context.dialogs == [("Hello world", "Guide")]
    assert res.check_finished() is False  # Because trigger_dialog sets _is_dialog_active to True


def test_handle_camera_zoom_and_reset() -> None:
    """Verifies camera zoom and reset delegation to camera resolver."""
    camera = MagicMock(spec=CameraResolver)
    context = DummyContext(camera_resolver=camera)

    res_zoom = handle_camera_zoom(
        step=CutsceneStepCameraZoom(action="camera_zoom", zoom=2.0, duration=1.0),
        context=context,
    )
    assert res_zoom.is_complete is True
    camera.zoom_to.assert_called_once_with(target_zoom=2.0, duration=1.0)

    res_reset = handle_camera_reset(
        step=CutsceneStepCameraReset(action="camera_reset", duration=0.5),
        context=context,
    )
    assert res_reset.is_complete is True
    camera.reset_zoom.assert_called_once_with(duration=0.5)


def test_handle_parallel_and_sequential_empty() -> None:
    """Verifies empty composite steps return immediate completion."""
    context = DummyContext()

    res_par = handle_parallel(step=CutsceneStepParallel(action="parallel", steps=[]), context=context)
    assert res_par.is_complete is True

    res_seq = handle_sequential(step=CutsceneStepSequential(action="sequential", steps=[]), context=context)
    assert res_seq.is_complete is True


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-005", hash="601e2")
def test_handle_play_animation() -> None:
    """Verifies play_animation waits for non-looping completion and returns immediately when wait=False."""
    animator = MagicMock()
    animator.get_animation_textures.return_value = ["f1", "f2", "f3", "f4", "f5"]
    entity = MovingEntity(position=Point(x=10.0, y=10.0), animator=animator)
    entity.walk_fps = 10.0
    resolver = MagicMock(spec=EntityResolver)
    resolver.get_entity.return_value = entity
    context = DummyContext(entity_resolver=resolver)

    res_wait = handle_play_animation(
        step=CutsceneStepPlayAnimation(
            action="play_animation", entity_id="npc", animation="wave", loop=False, wait=True
        ),
        context=context,
    )
    assert entity.current_action == "wave"
    assert res_wait.check_finished() is False
    entity.update(delta_time=0.5)
    assert res_wait.check_finished() is True

    res_nowait = handle_play_animation(
        step=CutsceneStepPlayAnimation(
            action="play_animation", entity_id="npc", animation="idle", loop=True, wait=False
        ),
        context=context,
    )
    assert res_nowait.is_complete is True
    assert entity.current_action == "idle"

    resolver.get_entity.return_value = None
    res_missing = handle_play_animation(
        step=CutsceneStepPlayAnimation(action="play_animation", entity_id="missing", animation="wave"),
        context=context,
    )
    assert res_missing.is_complete is True


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-006", hash="1de63")
def test_handle_wait() -> None:
    """Verifies wait handler completes once simulated context elapsed_time reaches duration."""
    context = DummyContext()
    res_zero = handle_wait(step=CutsceneStepWait(action="wait", duration=0.0), context=context)
    assert res_zero.is_complete is True

    res = handle_wait(step=CutsceneStepWait(action="wait", duration=1.5), context=context)
    assert res.check_finished() is False
    context.elapsed_time = 1.0
    assert res.check_finished() is False
    context.elapsed_time = 1.5
    assert res.check_finished() is True
