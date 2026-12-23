"""Unit tests for CutscenePreviewPlayer and runtime preview cutscene override."""

from unittest.mock import MagicMock

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.cutscene.preview_player import CutscenePreviewPlayer
from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.run_dialog import RunConfigurationDialog
from pacdesigner.preview.state_builder import PreviewStateBuilder
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.events.cutscene import CutsceneStartRequestedEvent
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepParallel,
    CutsceneStepPlayAnimation,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.presentation.preview_bootstrap import _inject_preview_state


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-005", hash="aa9d0")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-005-C-001", hash="9fb9c")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-005-C-002", hash="0ffe5")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-005-C-003", hash="1d416")
def test_preview_player_walk_dialog_callout_parallel_and_clean_restore(qtbot: QtBot) -> None:
    """Verifies non-mutating choreography preview, auto-advancing callouts, step, and restore."""
    scene = SceneIO.create_empty_scene(scene_id="prev_room")
    scene.player.start_point = PixelPoint(x=40, y=40)
    scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=400, y=0),
            PixelPoint(x=400, y=300),
            PixelPoint(x=0, y=300),
        ]
    )
    scene.cutscenes["demo"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=200, y=40)),
        CutsceneStepParallel(
            action="parallel",
            steps=[
                CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="right"),
                CutsceneStepPlayAnimation(
                    action="play_animation", entity_id="player", animation="wave", loop=False, wait=True
                ),
            ],
        ),
        CutsceneStepStartDialog(action="start_dialog", dialog="ink:hello", speaker="Hero"),
        CutsceneStepCameraZoom(action="camera_zoom", zoom=1.8, duration=0.5, wait=True),
        CutsceneStepWait(action="wait", duration=0.25),
    ]
    ctx = DocumentContext(scene=scene)
    assert ctx.is_dirty is False

    player = CutscenePreviewPlayer(context=ctx, walk_speed=160.0, dialog_preview_delay=1.0)
    player.play(cutscene_id="demo")
    assert player.is_playing is True

    # Walk 160px at 160px/s -> reaches (200, 40) in 1.0s
    player.tick(delta_time=0.5)
    assert player.entity_states["player"].position.x == pytest.approx(120.0, abs=2.0)

    # Pause holds state
    player.pause()
    assert player.is_paused is True
    player.tick(delta_time=1.0)
    assert player.entity_states["player"].position.x == pytest.approx(120.0, abs=2.0)

    # Resume and finish walk (0.5s remaining) + parallel (0.5s) -> enters start_dialog
    player.play(cutscene_id="demo")
    player.tick(delta_time=0.6)
    assert player.entity_states["player"].direction == "right"
    assert player.entity_states["player"].animation == "wave"
    assert player.active_callout is not None
    assert player.active_callout.text == "ink:hello"
    player.step_forward()
    assert player.active_callout is None

    # Stop restores exact snapshot without dirtying DocumentContext or mutating SceneModel
    player.stop()
    assert player.entity_states["player"].position.x == pytest.approx(40.0)
    assert player.camera_zoom == pytest.approx(1.0)
    assert ctx.is_dirty is False
    assert ctx.scene.player.start_point == PixelPoint(x=40, y=40)


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-005-C-004", hash="3c88d")
def test_runtime_preview_initial_cutscene_override_end_to_end(qtbot: QtBot) -> None:
    """Verifies RunConfigurationDialog, PreviewStateBuilder, and preview_bootstrap trigger override."""
    scene = SceneIO.create_empty_scene(scene_id="boot_room")
    scene.cutscenes["boss_intro"] = [CutsceneStepWait(action="wait", duration=0.5)]
    ctx = DocumentContext(scene=scene)

    dialog = RunConfigurationDialog(context=ctx)
    qtbot.addWidget(dialog)
    idx = dialog._cutscene_combo.findData("boss_intro")
    assert idx >= 0
    dialog._cutscene_combo.setCurrentIndex(idx)
    config = dialog.get_preview_config()
    assert isinstance(config, PreviewConfigModel)
    assert config.initial_cutscene_override == "boss_intro"

    payload = PreviewStateBuilder.build_savegame_payload(config=config)
    assert payload.custom_data["initial_cutscene_override"] == "boss_intro"

    gameplay_view = MagicMock()
    gameplay_view.ink_runner.story = None
    gameplay_view.scene_manager.current_scene = scene
    _inject_preview_state(gameplay_view=gameplay_view, state_payload=payload)

    published_events = [call.kwargs["event"] for call in gameplay_view.event_bus.publish.call_args_list]
    cutscene_events = [ev for ev in published_events if isinstance(ev, CutsceneStartRequestedEvent)]
    assert len(cutscene_events) == 1
    assert cutscene_events[0].cutscene_id == "boss_intro"


def test_step_forward_from_idle_starts_first_action_and_pauses(qtbot: QtBot) -> None:
    """Verifies pressing Step while idle executes the first action and pauses playback."""
    scene = SceneIO.create_empty_scene(scene_id="step_idle_room")
    scene.player.start_point = PixelPoint(x=20, y=20)
    scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=400, y=0),
            PixelPoint(x=400, y=300),
            PixelPoint(x=0, y=300),
        ]
    )
    scene.cutscenes["seq"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=150, y=60)),
        CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="left"),
    ]
    ctx = DocumentContext(scene=scene)
    ctx.set_selection(item_id="cutscene:seq")

    player = CutscenePreviewPlayer(context=ctx)
    assert player.is_playing is False
    assert player.is_paused is False

    player.step_forward()
    assert player.is_paused is True
    assert player.is_playing is False
    assert player.entity_states["player"].position.x == pytest.approx(150.0, abs=2.0)
    assert player.entity_states["player"].direction == "down"

    # Second Step advances to face_entity and completes the cutscene
    player.step_forward()
    assert player.entity_states["player"].direction == "left"
    assert player.is_paused is False
    assert ctx.is_dirty is False
