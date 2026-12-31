"""Comprehensive unit tests covering drawing_commands lifecycle commands."""

import pytest

from pacdesigner.commands.drawing_commands import (
    AddDrawingCommand,
    AttachEntityComponentCommand,
    DeleteDrawingCommand,
    DetachEntityComponentCommand,
    MoveDrawingCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.drawings import EmbeddedHotspotModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_add_and_delete_drawing_commands() -> None:
    """Verify AddDrawingCommand and DeleteDrawingCommand redo/undo operations."""
    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="statue_1",
        image="statue.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=80)),
    )

    add_cmd = AddDrawingCommand(context=context, drawing=drawing)
    add_cmd.redo()
    assert context.get_drawing(drawing_id="statue_1") is not None
    assert context.is_dirty

    add_cmd.undo()
    assert context.get_drawing(drawing_id="statue_1") is None

    # Re-add and then delete
    add_cmd.redo()
    assert context.get_drawing(drawing_id="statue_1") is not None

    del_cmd = DeleteDrawingCommand(context=context, drawing_id="statue_1")
    del_cmd.redo()
    assert context.get_drawing(drawing_id="statue_1") is None

    del_cmd.undo()
    assert context.get_drawing(drawing_id="statue_1") is not None


@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-007", hash="b7d1a")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-008", hash="4c83f")
def test_attach_and_detach_components_commands() -> None:
    """Verify AttachEntityComponentCommand and DetachEntityComponentCommand."""
    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="hero_npc",
        image="hero.png",
        movement=None,
    )
    context.scene.scenery.drawings = [drawing]

    # Attach Hotspot
    hs_cmd = AttachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="hotspot")
    hs_cmd.redo()
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "New Hotspot"

    hs_cmd.undo()
    assert drawing.hotspot is None

    # Attach Movement
    mv_cmd = AttachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="movement")
    mv_cmd.redo()
    assert drawing.movement is not None

    mv_cmd.undo()
    assert drawing.movement is None

    # Attach Obstacle
    obs_cmd = AttachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="obstacle")
    obs_cmd.redo()
    assert drawing.blocks_movement is True

    obs_cmd.undo()
    assert drawing.blocks_movement is False

    # Detach with saved state
    drawing.hotspot = EmbeddedHotspotModel(name="Custom Hero", actions={"look": "text"})
    detach_hs = DetachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="hotspot")
    detach_hs.redo()
    assert drawing.hotspot is None
    detach_hs.undo()
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Custom Hero"

    # Detach movement with saved state
    from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig

    drawing.movement = StationaryMovementConfig(position=PixelPoint(x=50, y=50))
    detach_mv = DetachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="movement")
    detach_mv.redo()
    assert drawing.movement is None
    detach_mv.undo()
    assert drawing.movement is not None

    # Detach obstacle with saved state
    drawing.blocks_movement = True
    drawing.obstacle_depth_y = 12
    detach_obs = DetachEntityComponentCommand(context=context, drawing_id="hero_npc", component_type="obstacle")
    detach_obs.redo()
    assert drawing.blocks_movement is False
    detach_obs.undo()
    assert drawing.blocks_movement is True
    assert drawing.obstacle_depth_y == 12


def test_move_drawing_command_all_branches() -> None:
    """Verify MoveDrawingCommand handling static, moving image, and missing targets."""
    context = DocumentContext()
    img_drawing = MovingImageDrawingModel(
        id="fly_bird",
        image="bird.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
        movement=None,
    )
    context.scene.scenery.drawings = [img_drawing]

    move_cmd = MoveDrawingCommand(context=context, drawing_id="fly_bird", delta_x=5, delta_y=10)
    move_cmd.redo()
    assert img_drawing.drawbox is not None
    assert img_drawing.drawbox.bottom_left.x == 5
    assert img_drawing.drawbox.bottom_left.y == 10

    move_cmd.undo()
    assert img_drawing.drawbox.bottom_left.x == 0
    assert img_drawing.drawbox.bottom_left.y == 0

    # Missing drawing guard
    missing_cmd = MoveDrawingCommand(context=context, drawing_id="non_existent", delta_x=1, delta_y=1)
    missing_cmd.redo()
    missing_cmd.undo()


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-007", hash="b7d1a")
@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-001", hash="0f19c")
def test_attach_detach_and_delete_drawing_audio_emitter() -> None:
    """Verify audio emitter attach/detach and DeleteDrawingCommand cleanup with undo/redo."""
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(id="bat_patrol", image="bat.yaml", movement=None)
    context.scene.scenery.drawings = [drawing]
    context.scene.audio = None

    # Attach default audio emitter (initializes SceneAudioConfig when None)
    attach_cmd = AttachEntityComponentCommand(context=context, drawing_id="bat_patrol", component_type="audio")
    attach_cmd.redo()
    emitter = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert emitter is not None
    assert emitter.id == "bat_patrol_audio"
    assert emitter.target_entity_id == "bat_patrol"
    assert emitter.bus == AudioBus.SFX

    attach_cmd.undo()
    assert context.get_drawing_audio_emitter(drawing_id="bat_patrol") is None

    # Unique ID collision handling when bat_patrol_audio already exists as static emitter
    context.scene.audio = SceneAudioConfig(
        emitters=[AudioEmitterModel(id="bat_patrol_audio", file="other.wav", bus=AudioBus.AMBIENCE)]
    )
    attach_cmd2 = AttachEntityComponentCommand(context=context, drawing_id="bat_patrol", component_type="audio")
    attach_cmd2.redo()
    emitter2 = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert emitter2 is not None
    assert emitter2.id == "bat_patrol_audio_2"

    # Detach and undo restores exact emitter
    detach_cmd = DetachEntityComponentCommand(context=context, drawing_id="bat_patrol", component_type="audio")
    detach_cmd.redo()
    assert context.get_drawing_audio_emitter(drawing_id="bat_patrol") is None
    assert len(context.scene.audio.emitters) == 1  # static emitter untouched

    detach_cmd.undo()
    restored = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert restored is not None
    assert restored.id == "bat_patrol_audio_2"

    # Deleting drawing removes bound emitter and undo restores both
    del_cmd = DeleteDrawingCommand(context=context, drawing_id="bat_patrol")
    del_cmd.redo()
    assert context.get_drawing(drawing_id="bat_patrol") is None
    assert context.get_drawing_audio_emitter(drawing_id="bat_patrol") is None
    assert len(context.scene.audio.emitters) == 1  # static emitter still untouched

    del_cmd.undo()
    assert context.get_drawing(drawing_id="bat_patrol") is not None
    restored_after_del = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert restored_after_del is not None
    assert restored_after_del.id == "bat_patrol_audio_2"


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-009", hash="3717f")
def test_update_drawing_asset_command_atomic_transitions() -> None:
    """Verify UpdateDrawingAssetCommand atomically transitions between standalone PNG and Object-Sheet manifest."""
    from pacdesigner.commands.drawing_commands import UpdateDrawingAssetCommand
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    context = DocumentContext()
    drawing = StaticImageDrawingModel(id="prop_1", image="assets/objects/lantern.png")
    context.scene.scenery.drawings = [drawing]

    # Standalone -> Object Sheet
    cmd_to_sheet = UpdateDrawingAssetCommand(
        context=context,
        drawing_id="prop_1",
        new_image="assets/objects/shop.yaml",
        new_object_id="barrel",
    )
    context.push_command(command=cmd_to_sheet)
    updated = context.get_drawing(drawing_id="prop_1")
    assert isinstance(updated, StaticImageDrawingModel)
    assert updated.image == "assets/objects/shop.yaml"
    assert updated.object_id == "barrel"

    # Object Sheet -> Standalone (clears object_id atomically without intermediate validation failure)
    cmd_to_png = UpdateDrawingAssetCommand(
        context=context,
        drawing_id="prop_1",
        new_image="assets/objects/crate.png",
        new_object_id=None,
    )
    context.push_command(command=cmd_to_png)
    updated2 = context.get_drawing(drawing_id="prop_1")
    assert isinstance(updated2, StaticImageDrawingModel)
    assert updated2.image == "assets/objects/crate.png"
    assert updated2.object_id is None

    # Undo back to Object Sheet, then undo back to original standalone
    context.undo_stack.undo()
    reverted1 = context.get_drawing(drawing_id="prop_1")
    assert isinstance(reverted1, StaticImageDrawingModel)
    assert reverted1.image == "assets/objects/shop.yaml"
    assert reverted1.object_id == "barrel"

    context.undo_stack.undo()
    reverted0 = context.get_drawing(drawing_id="prop_1")
    assert isinstance(reverted0, StaticImageDrawingModel)
    assert reverted0.image == "assets/objects/lantern.png"
    assert reverted0.object_id is None


def test_update_drawing_shadow_and_vertical_offsets_clear_and_undo() -> None:
    """UpdateDrawingShadowCommand and UpdateDrawingVerticalOffsetsCommand support None inheritance and undo."""
    from pacdesigner.commands.drawing_commands import (
        UpdateDrawingShadowCommand,
        UpdateDrawingVerticalOffsetsCommand,
    )
    from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    context = DocumentContext()
    sprite = AnimatedSpriteDrawingModel(
        id="npc_1",
        image="shared/sprites/npc/npc.yaml",
        movement=StationaryMovementConfig(type="stationary", position=PixelPoint(x=100, y=80)),
    )
    context.scene.scenery.drawings.append(sprite)
    assert sprite.draw_shadow is None
    assert sprite.anchor_offset_y is None
    assert sprite.elevation is None

    # Set shadow override -> undo -> redo -> clear back to None -> undo
    context.push_command(command=UpdateDrawingShadowCommand(context=context, drawing_id="npc_1", draw_shadow=True))
    assert sprite.draw_shadow is True
    context.undo_stack.undo()
    assert sprite.draw_shadow is None
    context.undo_stack.redo()
    assert sprite.draw_shadow is True

    context.push_command(command=UpdateDrawingShadowCommand(context=context, drawing_id="npc_1", draw_shadow=None))
    assert sprite.draw_shadow is None
    context.undo_stack.undo()
    assert sprite.draw_shadow is True

    # Two-tier live preview commit for vertical offsets from None baseline, then clear back to None
    sprite.anchor_offset_y = 14
    context.push_command(
        command=UpdateDrawingVerticalOffsetsCommand(
            context=context,
            drawing_id="npc_1",
            anchor_offset_y=14,
            old_anchor_offset_y=None,
            has_old_anchor_offset_y=True,
        )
    )
    assert sprite.anchor_offset_y == 14
    context.undo_stack.undo()
    assert sprite.anchor_offset_y is None
    context.undo_stack.redo()
    assert sprite.anchor_offset_y == 14

    context.push_command(
        command=UpdateDrawingVerticalOffsetsCommand(
            context=context,
            drawing_id="npc_1",
            clear_anchor_offset_y=True,
        )
    )
    assert sprite.anchor_offset_y is None
    context.undo_stack.undo()
    assert sprite.anchor_offset_y == 14

    context.push_command(
        command=UpdateDrawingVerticalOffsetsCommand(
            context=context,
            drawing_id="npc_1",
            elevation=45,
            old_elevation=None,
            has_old_elevation=True,
        )
    )
    assert sprite.elevation == 45
    context.push_command(
        command=UpdateDrawingVerticalOffsetsCommand(
            context=context,
            drawing_id="npc_1",
            clear_elevation=True,
        )
    )
    assert sprite.elevation is None
    context.undo_stack.undo()
    assert sprite.elevation == 45
    context.undo_stack.undo()
    assert sprite.elevation is None


def test_update_drawing_obstacle_command_undo_redo() -> None:
    """UpdateDrawingObstacleCommand atomically updates blocks_movement, obstacle_depth_y, and obstacle_width."""
    from pacdesigner.commands.drawing_commands import UpdateDrawingObstacleCommand

    context = DocumentContext()
    prop = StaticImageDrawingModel(
        id="crate_1",
        image="assets/objects/crate.png",
        blocks_movement=False,
        obstacle_depth_y=10,
        obstacle_width=None,
    )
    context.scene.scenery.drawings.append(prop)

    # Toggle blocks_movement
    context.push_command(
        command=UpdateDrawingObstacleCommand(
            context=context,
            drawing_id="crate_1",
            blocks_movement=True,
        )
    )
    assert prop.blocks_movement is True
    context.undo_stack.undo()
    assert prop.blocks_movement is False
    context.undo_stack.redo()
    assert prop.blocks_movement is True

    # Two-tier preview commit for obstacle_depth_y
    prop.obstacle_depth_y = 26
    context.push_command(
        command=UpdateDrawingObstacleCommand(
            context=context,
            drawing_id="crate_1",
            obstacle_depth_y=26,
            old_obstacle_depth_y=10,
        )
    )
    assert prop.obstacle_depth_y == 26
    context.undo_stack.undo()
    assert prop.obstacle_depth_y == 10
    context.undo_stack.redo()
    assert prop.obstacle_depth_y == 26

    # Two-tier preview commit for obstacle_width from None -> 80, then clear back to None
    prop.obstacle_width = 80
    context.push_command(
        command=UpdateDrawingObstacleCommand(
            context=context,
            drawing_id="crate_1",
            obstacle_width=80,
            old_obstacle_width=None,
            has_old_obstacle_width=True,
        )
    )
    assert prop.obstacle_width == 80
    context.undo_stack.undo()
    assert prop.obstacle_width is None
    context.undo_stack.redo()
    assert prop.obstacle_width == 80

    context.push_command(
        command=UpdateDrawingObstacleCommand(
            context=context,
            drawing_id="crate_1",
            clear_obstacle_width=True,
        )
    )
    assert prop.obstacle_width is None
    context.undo_stack.undo()
    assert prop.obstacle_width == 80
