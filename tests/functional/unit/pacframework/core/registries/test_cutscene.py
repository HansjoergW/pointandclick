"""Unit tests for CutsceneStepRegistry, built-in handlers, and Cutscenes 2.0 execution."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.narrative.cutscene_runner import CutsceneRunner, CutsceneState
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepStartDialog,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.controllers.patrol import PatrolMovementController
from pacframework.core.navigation.geometry import Direction, Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.registries.cutscene import (
    CameraResolver,
    CutsceneContext,
    CutsceneStepRegistry,
    EntityResolver,
    StepExecutionResultModel,
)
from pacframework.core.scene.entities import MovingEntity, PlayerCharacterEntity


class DummyCutsceneContext:
    """Mock context implementing CutsceneContext protocol."""

    def __init__(self) -> None:
        self.mock_entity_resolver = MagicMock(spec=EntityResolver)
        self.mock_camera_resolver = MagicMock(spec=CameraResolver)
        self.dialogs: list[tuple[str, str | None]] = []
        self._is_dialog_active: bool = False
        self._entity_origins: dict[str, Point] = {}
        self._elapsed_time: float = 0.0

    @property
    def elapsed_time(self) -> float:
        return self._elapsed_time

    @property
    def entity_resolver(self) -> EntityResolver:
        return self.mock_entity_resolver

    @property
    def camera_resolver(self) -> CameraResolver | None:
        return self.mock_camera_resolver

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


def test_cutscene_context_protocol_conformance() -> None:
    """Verifies that DummyCutsceneContext conforms to CutsceneContext Protocol."""
    ctx = DummyCutsceneContext()
    assert isinstance(ctx, CutsceneContext)


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-004", hash="daf9a")
def test_cutscene_step_registry_custom_registration() -> None:
    """Verifies custom cutscene action handler registration and dispatching."""
    custom_registry = CutsceneStepRegistry(name="test_registry")
    executed_steps = []

    @custom_registry.register(action="custom_effect")
    def handle_custom(*, step: CutsceneStepModel, context: CutsceneContext) -> StepExecutionResultModel:
        executed_steps.append(step.action)
        return StepExecutionResultModel(is_complete=True)

    assert custom_registry.has_handler(action="custom_effect") is True
    assert custom_registry.has_handler(action="non_existent") is False

    pause_step = CutsceneStepPauseEntity(action="pause_entity", entity_id="player")
    ctx = DummyCutsceneContext()
    # Unregistered handler in custom_registry returns completed immediately
    result = custom_registry.execute_step(step=pause_step, context=ctx)
    assert result.check_finished() is True


def test_cutscene_step_handlers_individual_branches() -> None:
    """Verifies edge cases and branches in built-in cutscene handlers."""
    from pacframework.core.narrative.cutscenes.models import CutsceneStepSequential
    from pacframework.core.registries.cutscene import cutscene_step_registry

    ctx = DummyCutsceneContext()
    ctx.mock_entity_resolver.get_entity.return_value = None

    # Missing entity branches
    walk_step = CutsceneStepWalkTo(action="walk_to", entity_id="missing", position=PixelPoint(x=10, y=10))
    res_walk = cutscene_step_registry.execute_step(step=walk_step, context=ctx)
    assert res_walk.check_finished() is True

    ret_step = CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="missing")
    res_ret = cutscene_step_registry.execute_step(step=ret_step, context=ctx)
    assert res_ret.check_finished() is True

    # Return with entity present but no origin stored
    mock_ent = MagicMock()
    ctx.mock_entity_resolver.get_entity.return_value = mock_ent
    res_no_origin = cutscene_step_registry.execute_step(step=ret_step, context=ctx)
    assert res_no_origin.check_finished() is True

    # Empty sequential and parallel steps
    res_empty_seq = cutscene_step_registry.execute_step(
        step=CutsceneStepSequential(action="sequential", steps=[]), context=ctx
    )
    assert res_empty_seq.check_finished() is True

    res_empty_par = cutscene_step_registry.execute_step(
        step=CutsceneStepParallel(action="parallel", steps=[]), context=ctx
    )
    assert res_empty_par.check_finished() is True

    # Sequential execution with children
    seq_step = CutsceneStepSequential(
        action="sequential",
        steps=[
            CutsceneStepFaceEntity(action="face_entity", entity_id="ent", direction="left"),
            CutsceneStepFaceEntity(action="face_entity", entity_id="ent", direction="right"),
        ],
    )
    res_seq = cutscene_step_registry.execute_step(step=seq_step, context=ctx)
    assert res_seq.check_finished() is True


def _build_reference_cutscene_steps() -> list[CutsceneStepModel]:
    """Helper creating reference cutscene steps for test."""
    walk_steps: list[CutsceneStepModel] = [
        CutsceneStepWalkTo(  # type: ignore[reportCallIssue,reportAssignmentType]
            action="walk_to",
            entity_id="old_man",
            position=PixelPoint(x=310, y=50),
            store_origin=True,
        ),
        CutsceneStepWalkTo(  # type: ignore[reportCallIssue,reportAssignmentType]
            action="walk_to",
            entity_id="player",
            position=PixelPoint(x=345, y=50),
            store_origin=True,
        ),
    ]
    face_steps: list[CutsceneStepModel] = [
        CutsceneStepFaceEntity(action="face_entity", entity_id="old_man", direction="right"),
        CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="left"),
    ]
    return_steps: list[CutsceneStepModel] = [
        CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="old_man"),
        CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="player"),
    ]
    return [
        CutsceneStepParallel(action="parallel", steps=walk_steps),
        CutsceneStepParallel(action="parallel", steps=face_steps),
        CutsceneStepCameraZoom(action="camera_zoom", zoom=1.4, duration=0.8, target_entity_id="old_man"),
        CutsceneStepStartDialog(action="start_dialog", dialog="ink:npc_talk", speaker="Old Man"),
        CutsceneStepCameraReset(action="camera_reset", duration=0.6),
        CutsceneStepParallel(action="parallel", steps=return_steps),
    ]


def _advance_entities_to_center(
    *,
    old_man: MovingEntity,
    player: PlayerCharacterEntity,
    runner: CutsceneRunner,
) -> None:
    """Advance simulation until entities arrive at center."""
    for _ in range(50):
        if not (old_man.is_moving or player.is_moving):
            break
        old_man.update(delta_time=0.5)
        player.update(delta_time=0.5)
        runner.update(delta_time=0.1)


def _advance_entities_to_origin(
    *,
    old_man: MovingEntity,
    player: PlayerCharacterEntity,
    runner: CutsceneRunner,
) -> tuple[int | None, int | None]:
    """Advance simulation back to origin and return observed arrival coords."""
    old_man_arrived: int | None = None
    player_arrived: int | None = None
    for _ in range(50):
        if not runner.is_active():
            break
        old_man.update(delta_time=0.5)
        player.update(delta_time=0.5)
        runner.update(delta_time=0.1)
        if old_man_arrived is None and int(old_man.x) == 400:
            old_man_arrived = 400
        if player_arrived is None and int(player.x) == 100:
            player_arrived = 100
    return old_man_arrived, player_arrived


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-003", hash="0194e")
def test_cutscene_runner_parallel_and_return_to_origin_flow() -> None:
    """Verifies Cutscenes 2.0 parallel movement, zoom, dialog, and return_to_origin."""
    player = PlayerCharacterEntity(position=Point(x=100.0, y=50.0), speed=100.0)
    old_man = MovingEntity(
        position=Point(x=400.0, y=50.0),
        speed=100.0,
        movement_controller=PatrolMovementController(
            patrol_path=[Point(x=380.0, y=50.0), Point(x=420.0, y=50.0)],
            patrol_mode="pingpong",
        ),
    )
    entities: dict[str, MovingEntity] = {"player": player, "old_man": old_man}

    class Resolver:
        def get_entity(self, *, entity_id: str) -> MovingEntity | None:
            return entities.get(entity_id)

        def get_active_walkboxes(self) -> None:
            return None

    camera_mock = MagicMock(spec=CameraResolver)
    dialog_active = False
    dialog_calls: list[tuple[str, str | None]] = []

    def trigger_dialog(*, dialog_payload: str, speaker_name: str | None = None) -> None:
        nonlocal dialog_active
        dialog_calls.append((dialog_payload, speaker_name))
        dialog_active = True

    runner = CutsceneRunner(
        entity_resolver=Resolver(),
        event_bus=EventBus(),
        camera_resolver=camera_mock,
        dialog_trigger_fn=trigger_dialog,
        is_dialog_active_fn=lambda: dialog_active,
    )

    steps = _build_reference_cutscene_steps()
    runner.start_cutscene(cutscene_id="street_old_man", steps=steps)
    assert runner.is_active() is True
    assert old_man.is_moving is True
    assert player.is_moving is True

    _advance_entities_to_center(old_man=old_man, player=player, runner=runner)
    assert int(old_man.x) == 310
    assert int(player.x) == 345
    assert old_man.current_direction == Direction.EAST
    assert player.current_direction == Direction.WEST
    assert camera_mock.zoom_to.called
    assert len(dialog_calls) == 1
    assert runner.state == CutsceneState.WAITING_FOR_ASYNC

    dialog_active = False
    runner.update(delta_time=0.1)
    assert camera_mock.reset_zoom.called

    old_x, player_x = _advance_entities_to_origin(old_man=old_man, player=player, runner=runner)
    assert old_x == 400
    assert player_x == 100
    assert old_man.paused is False
    assert isinstance(old_man.movement_controller, PatrolMovementController)
    assert runner.is_active() is False
