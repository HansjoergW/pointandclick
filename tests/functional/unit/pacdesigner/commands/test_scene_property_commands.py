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
from pacframework.core.navigation.pixel_geometry import PixelPoint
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
        start_point=PixelPoint(x=150, y=250),
        initial_action="walk",
        perspective_scaling=PerspectiveScalingModel(y_near=100, scale_near=1.0, y_far=300, scale_far=0.5),
    )
    context.push_command(command=cmd_player)
    assert context.scene.player.start_point == PixelPoint(x=150, y=250)
    assert context.scene.player.initial_action == "walk"
    assert context.scene.player.perspective_scaling is not None

    # 2. Add entrance
    cmd_entrance = SetEntranceCommand(
        context=context,
        entrance_id="door_left",
        entrance=EntranceModel(position=PixelPoint(x=50, y=100), direction="right"),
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
            start_point=PixelPoint(x=100, y=200),
        )
    )
    context.push_command(
        command=SetEntranceCommand(
            context=context,
            entrance_id="door_main",
            entrance=EntranceModel(position=PixelPoint(x=50, y=50), direction="down"),
        )
    )
    context.push_command(command=RemoveEntranceCommand(context=context, entrance_id="door_main"))
    context.undo_stack.undo()

    assert scene_loaded_count == 0


def test_update_world_bounds_command() -> None:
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


def test_update_world_bounds_command_reset_to_none_and_undo() -> None:
    """UpdateWorldBoundsCommand clears world_bounds when width/height are None and restores on undo."""
    from pacdesigner.commands.scene_property_commands import UpdateWorldBoundsCommand

    context = DocumentContext()
    context.push_command(command=UpdateWorldBoundsCommand(context=context, width=2560, height=720))
    assert context.scene.scenery.world_bounds is not None

    context.push_command(command=UpdateWorldBoundsCommand(context=context, width=None, height=None))
    assert context.scene.scenery.world_bounds is None

    context.undo_stack.undo()
    assert context.scene.scenery.world_bounds is not None
    assert context.scene.scenery.world_bounds.width == 2560
    assert context.scene.scenery.world_bounds.height == 720


def test_update_scene_perspective_scaling_command() -> None:
    """UpdateScenePerspectiveScalingCommand sets/clears scene.scenery.perspective_scaling with undo/redo."""
    from pacdesigner.commands.scene_property_commands import UpdateScenePerspectiveScalingCommand

    context = DocumentContext()
    assert context.scene.scenery.perspective_scaling is None

    ps = PerspectiveScalingModel(y_near=100, scale_near=1.5, y_far=350, scale_far=0.6)
    context.push_command(command=UpdateScenePerspectiveScalingCommand(context=context, perspective_scaling=ps))
    assert context.scene.scenery.perspective_scaling == ps

    context.undo_stack.undo()
    assert context.scene.scenery.perspective_scaling is None

    context.undo_stack.redo()
    assert context.scene.scenery.perspective_scaling == ps

    context.push_command(command=UpdateScenePerspectiveScalingCommand(context=context, perspective_scaling=None))
    assert context.scene.scenery.perspective_scaling is None

    context.undo_stack.undo()
    assert context.scene.scenery.perspective_scaling == ps


def test_update_player_property_command_inheritance_flag() -> None:
    """UpdatePlayerPropertyCommand toggles is_inheriting_perspective atomically with undo/redo."""
    context = DocumentContext()
    assert context.scene.player.is_inheriting_perspective is True

    context.push_command(
        command=UpdatePlayerPropertyCommand(
            context=context,
            clear_perspective_scaling=True,
            is_inheriting_perspective=False,
        )
    )
    assert context.scene.player.is_inheriting_perspective is False
    assert context.scene.player.perspective_scaling is None

    context.undo_stack.undo()
    assert context.scene.player.is_inheriting_perspective is True


def test_update_player_property_command_draw_shadow() -> None:
    """UpdatePlayerPropertyCommand toggles and clears player.draw_shadow atomically with undo/redo."""
    context = DocumentContext()
    assert context.scene.player.draw_shadow is None

    context.push_command(command=UpdatePlayerPropertyCommand(context=context, draw_shadow=True))
    assert context.scene.player.draw_shadow is True

    context.undo_stack.undo()
    assert context.scene.player.draw_shadow is None

    context.undo_stack.redo()
    assert context.scene.player.draw_shadow is True

    context.push_command(command=UpdatePlayerPropertyCommand(context=context, clear_draw_shadow=True))
    assert context.scene.player.draw_shadow is None

    context.undo_stack.undo()
    assert context.scene.player.draw_shadow is True


def test_update_player_property_command_clear_vertical_offsets_and_baseline_none() -> None:
    """UpdatePlayerPropertyCommand supports setting, clearing to None, and undoing back to None baseline."""
    context = DocumentContext()
    assert context.scene.player.anchor_offset_y is None
    assert context.scene.player.elevation is None

    # Simulate two-tier live preview commit from None baseline
    context.scene.player.anchor_offset_y = 14
    context.push_command(
        command=UpdatePlayerPropertyCommand(
            context=context,
            anchor_offset_y=14,
            old_anchor_offset_y=None,
            has_old_anchor_offset_y=True,
        )
    )
    assert context.scene.player.anchor_offset_y == 14

    context.undo_stack.undo()
    assert context.scene.player.anchor_offset_y is None

    context.undo_stack.redo()
    assert context.scene.player.anchor_offset_y == 14

    # Clear back to None (inherit)
    context.push_command(command=UpdatePlayerPropertyCommand(context=context, clear_anchor_offset_y=True))
    assert context.scene.player.anchor_offset_y is None

    context.undo_stack.undo()
    assert context.scene.player.anchor_offset_y == 14

    # Same for elevation
    context.push_command(
        command=UpdatePlayerPropertyCommand(
            context=context,
            elevation=30,
            old_elevation=None,
            has_old_elevation=True,
        )
    )
    assert context.scene.player.elevation == 30
    context.push_command(command=UpdatePlayerPropertyCommand(context=context, clear_elevation=True))
    assert context.scene.player.elevation is None
    context.undo_stack.undo()
    assert context.scene.player.elevation == 30
    context.undo_stack.undo()
    assert context.scene.player.elevation is None
