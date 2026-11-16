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


def test_scene_property_commands_do_not_emit_scene_loaded() -> None:
    """Verify scene property and entrance commands do not emit scene_loaded."""
    context = DocumentContext()
    scene_loaded_count = 0

    def _on_scene_loaded() -> None:
        nonlocal scene_loaded_count
        scene_loaded_count += 1

    context.scene_loaded.connect(_on_scene_loaded)

    context.push_command(
        command=UpdateEnvironmentPropertyCommand(
            context=context,
            background_image="bg_new.png",
        )
    )
    context.push_command(
        command=UpdatePlayerPropertyCommand(
            context=context,
            start_point=Point(x=100.0, y=200.0),
        )
    )
    context.push_command(
        command=SetEntranceCommand(
            context=context,
            entrance_id="door_main",
            entrance=EntranceModel(position=Point(x=50.0, y=50.0), direction="down"),
        )
    )
    context.push_command(command=RemoveEntranceCommand(context=context, entrance_id="door_main"))
    context.undo_stack.undo()

    assert scene_loaded_count == 0


def test_update_world_bounds_command(qapp: QCoreApplication) -> None:
    """UpdateWorldBoundsCommand sets world_bounds and restores None on undo."""
    from pacdesigner.commands.scene_property_commands import UpdateWorldBoundsCommand

    context = DocumentContext()
    assert context.scene.scenery.world_bounds is None

    context.push_command(command=UpdateWorldBoundsCommand(context=context, width=3840, height=720))
    assert context.scene.scenery.world_bounds is not None
    assert context.scene.scenery.world_bounds.width == 3840
    assert context.scene.scenery.world_bounds.height == 720

    context.undo_stack.undo()
    assert context.scene.scenery.world_bounds is None
