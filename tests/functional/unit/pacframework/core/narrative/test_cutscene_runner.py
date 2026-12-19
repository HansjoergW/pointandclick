"""Unit tests for CutsceneRunner and declarative action sequences."""

from unittest.mock import MagicMock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events import CutsceneStartRequestedEvent, EventBus
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepPauseEntity,
    CutsceneStepPlayAnimation,
    CutsceneStepResumeEntity,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.controllers.patrol import PatrolMovementController
from pacframework.core.navigation.geometry import Direction, Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import MovingEntity, PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager


@pytest.mark.feature("F-FW-NARRATIVE-CUTSCENES-005", hash="58710")
@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-001", hash="87a21")
def test_cutscene_runner_step_execution():
    """Test step execution sequence (pause, face, walk, dialog, resume)."""
    scenes_path = SUPPORT_RESOURCES_DIR / "data" / "scenes"
    assets_path = SUPPORT_RESOURCES_DIR
    scene_manager = SceneManager(scenes_path=scenes_path, assets_path=assets_path)
    scene_manager.load_scene(scene_id="scene_primary")

    player = PlayerCharacterEntity(position=Point(x=100.0, y=80.0), speed=100.0)
    npc = MovingEntity(
        position=Point(x=350.0, y=80.0),
        speed=50.0,
        movement_controller=PatrolMovementController(
            patrol_path=[Point(x=350.0, y=80.0), Point(x=400.0, y=80.0)],
            patrol_mode="pingpong",
        ),
    )
    npc.facing_angle = 0.0

    scene_manager.register_entity(entity_id="player", entity=player)
    scene_manager.register_entity(entity_id="npc_character", entity=npc)

    triggered_dialogs = []
    dialog_active = False

    def start_dialog_cb(*, dialog_payload: str, speaker_name: str | None = None):
        triggered_dialogs.append(dialog_payload)
        nonlocal dialog_active
        dialog_active = True

    def is_dialog_active_cb() -> bool:
        return dialog_active

    runner = CutsceneRunner(
        entity_resolver=scene_manager,
        event_bus=EventBus(),
        dialog_trigger_fn=start_dialog_cb,
        is_dialog_active_fn=is_dialog_active_cb,
    )

    steps = [
        CutsceneStepPauseEntity(action="pause_entity", entity_id="npc_character"),
        CutsceneStepFaceEntity(action="face_entity", entity_id="npc_character", direction="right"),
        CutsceneStepWalkTo(
            action="walk_to",
            entity_id="player",
            target="relative_entity",
            target_entity_id="npc_character",
            offset=PixelPoint(x=-15, y=0),
        ),
        CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="left"),
        CutsceneStepStartDialog(action="start_dialog", dialog="ink:npc_talk"),
        CutsceneStepResumeEntity(action="resume_entity", entity_id="npc_character"),
    ]

    runner.start_cutscene(cutscene_id="test_seq", steps=steps)

    assert npc.paused is True
    assert npc.current_direction == Direction.EAST
    assert player.is_moving is True

    # Simulate player arrival at target position (335, 80)
    while player.is_moving:
        player.update(delta_time=1.0)

    # CutsceneRunner ticks and processes arrival -> turns player left -> triggers dialog
    runner.update(delta_time=0.1)
    assert player.current_direction == Direction.WEST
    assert triggered_dialogs == ["ink:npc_talk"]
    assert runner.waiting_for_dialog is True

    # Simulate dialog closing
    dialog_active = False
    runner.update(delta_time=0.1)

    # Cutscene finishes -> resumes NPC
    assert npc.paused is False
    assert runner.is_active() is False


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-007", hash="a6fa7")
def test_cutscene_runner_subscribes_to_cutscene_start_requested_event() -> None:
    """Verifies that CutsceneRunner handles CutsceneStartRequestedEvent directly from EventBus."""
    scenes_path = SUPPORT_RESOURCES_DIR / "data" / "scenes"
    assets_path = SUPPORT_RESOURCES_DIR
    scene_manager = SceneManager(scenes_path=scenes_path, assets_path=assets_path)
    scene_manager.load_scene(scene_id="scene_primary")

    player = PlayerCharacterEntity(position=Point(x=100.0, y=80.0), speed=100.0)
    scene_manager.register_entity(entity_id="player", entity=player)

    event_bus = EventBus()
    runner = CutsceneRunner(
        entity_resolver=scene_manager,
        event_bus=event_bus,
    )

    steps: list[CutsceneStepModel] = [
        CutsceneStepWalkTo(
            action="walk_to",
            entity_id="player",
            position=PixelPoint(x=200, y=80),
        ),
    ]
    event_bus.publish(
        event=CutsceneStartRequestedEvent(
            cutscene_id="event_seq",
            steps=steps,
        )
    )

    assert runner.is_active() is True
    assert runner.current_cutscene_id == "event_seq"


@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-005", hash="601e2")
@pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-005-C-006", hash="1de63")
def test_cutscene_runner_play_animation_and_wait() -> None:
    """Verifies CutsceneRunner executes wait and play_animation steps deterministically."""
    scenes_path = SUPPORT_RESOURCES_DIR / "data" / "scenes"
    scene_manager = SceneManager(scenes_path=scenes_path, assets_path=SUPPORT_RESOURCES_DIR)
    scene_manager.load_scene(scene_id="scene_primary")

    animator = MagicMock()
    animator.get_animation_textures.return_value = ["f1", "f2", "f3", "f4"]
    player = PlayerCharacterEntity(position=Point(x=100.0, y=80.0), speed=100.0, animator=animator)
    player.walk_fps = 8.0
    scene_manager.register_entity(entity_id="player", entity=player)

    runner = CutsceneRunner(entity_resolver=scene_manager, event_bus=EventBus())
    steps: list[CutsceneStepModel] = [
        CutsceneStepPlayAnimation(action="play_animation", entity_id="player", animation="wave", loop=False, wait=True),
        CutsceneStepWait(action="wait", duration=0.5),
        CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="left"),
    ]
    runner.start_cutscene(cutscene_id="anim_wait", steps=steps)

    assert runner.is_active() is True
    assert player.current_action == "wave"
    player.update(delta_time=0.5)
    runner.update(delta_time=0.25)
    assert runner.is_active() is True
    runner.update(delta_time=0.25)
    assert runner.is_active() is False
    assert player.current_direction == Direction.WEST
