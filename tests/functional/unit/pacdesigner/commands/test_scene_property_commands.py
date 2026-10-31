"""Unit tests for scene property commands (environment and player)."""

from pathlib import Path

from pacdesigner.commands.scene_property_commands import (
    RemoveEntranceCommand,
    SetEntranceCommand,
    UpdateEnvironmentPropertyCommand,
    UpdatePlayerPropertyCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import PerspectiveScalingModel, SceneAudioConfig, SceneAudioTrackModel


def test_update_environment_property_command(tmp_path: Path) -> None:
    """Test updating background, foreground, and audio configuration with atomic undo."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    cmd = UpdateEnvironmentPropertyCommand(
        context=context,
        background_image="assets/backgrounds/bg_new.png",
        foreground_image="assets/backgrounds/fg_new.png",
        audio_config=SceneAudioConfig(music=SceneAudioTrackModel(file="assets/audio/theme.ogg")),
    )
    context.push_command(command=cmd)

    assert context.scene.scenery.background_image == "assets/backgrounds/bg_new.png"
    assert context.scene.scenery.foreground_image == "assets/backgrounds/fg_new.png"
    assert context.scene.audio is not None

    context.undo_stack.undo()
    assert context.scene.scenery.background_image == ""
    assert context.scene.scenery.foreground_image is None


def test_player_and_entrances_commands(tmp_path: Path) -> None:
    """Test modifying player start point and entrances with atomic undo."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    # 1. Update player properties
    cmd_player = UpdatePlayerPropertyCommand(
        context=context,
        start_point=Point(x=150.0, y=250.0),
        initial_action="walk",
        perspective_scaling=PerspectiveScalingModel(y_near=100.0, scale_near=1.0, y_far=300.0, scale_far=0.5),
    )
    context.push_command(command=cmd_player)
    assert context.scene.player.start_point == Point(x=150.0, y=250.0)
    assert context.scene.player.initial_action == "walk"
    assert context.scene.player.perspective_scaling is not None

    # 2. Add entrance
    cmd_entrance = SetEntranceCommand(
        context=context,
        entrance_id="door_left",
        entrance=EntranceModel(position=Point(x=50.0, y=100.0), direction="right"),
    )
    context.push_command(command=cmd_entrance)
    assert context.scene.player.entrances is not None
    assert "door_left" in context.scene.player.entrances

    # 3. Remove entrance
    cmd_del = RemoveEntranceCommand(context=context, entrance_id="door_left")
    context.push_command(command=cmd_del)
    assert "door_left" not in context.scene.player.entrances

    context.undo_stack.undo()
    assert "door_left" in context.scene.player.entrances
