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
