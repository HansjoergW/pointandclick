"""Unit tests for drawing visual property commands (position, size, speed, sprite asset)."""

from __future__ import annotations

from pacdesigner.commands.drawing_commands import UpdateDrawingAssetCommand
from pacdesigner.commands.drawing_visual_commands import (
    UpdateDrawingPositionCommand,
    UpdateDrawingSizeCommand,
    UpdateDrawingSpeedCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_update_drawing_position_command_redo_and_undo() -> None:
    """UpdateDrawingPositionCommand applies new position and restores previous position on undo."""
    ctx = DocumentContext()
    orig_pos = PixelPoint(x=100, y=50)
    new_pos = PixelPoint(x=145, y=80)
    drawing = StaticImageDrawingModel(id="crate", image="objects/crate.png", position=orig_pos)
    ctx.scene.scenery.drawings = [drawing]

    changed: list[str] = []
    ctx.drawing_changed.connect(changed.append)

    cmd = UpdateDrawingPositionCommand(context=ctx, drawing_id="crate", new_position=new_pos)
    ctx.push_command(command=cmd)
    assert drawing.position == new_pos
    assert changed == ["crate"]

    ctx.undo_stack.undo()
    assert drawing.position == orig_pos
    assert changed == ["crate", "crate"]

    ctx.undo_stack.redo()
    assert drawing.position == new_pos


def test_update_drawing_position_command_explicit_old_position() -> None:
    """Explicit old_position overrides live model value (supporting two-tier live preview)."""
    ctx = DocumentContext()
    orig_pos = PixelPoint(x=20, y=30)
    preview_pos = PixelPoint(x=60, y=90)
    drawing = StaticImageDrawingModel(id="box", image="objects/box.png", position=preview_pos)
    ctx.scene.scenery.drawings = [drawing]

    cmd = UpdateDrawingPositionCommand(
        context=ctx,
        drawing_id="box",
        new_position=preview_pos,
        old_position=orig_pos,
    )
    ctx.push_command(command=cmd)
    assert drawing.position == preview_pos

    ctx.undo_stack.undo()
    assert drawing.position == orig_pos


def test_update_drawing_size_command_redo_undo_and_native_reset() -> None:
    """UpdateDrawingSizeCommand mutates and reverses integer width/height and None native size."""
    ctx = DocumentContext()
    drawing = StaticImageDrawingModel(id="crate", image="objects/crate.png", position=PixelPoint(x=100, y=50))
    ctx.scene.scenery.drawings = [drawing]

    changed: list[str] = []
    ctx.drawing_changed.connect(changed.append)

    # None -> explicit (120, 80)
    ctx.push_command(command=UpdateDrawingSizeCommand(context=ctx, drawing_id="crate", new_width=120, new_height=80))
    assert drawing.width == 120
    assert drawing.height == 80
    assert changed == ["crate"]

    ctx.undo_stack.undo()
    assert drawing.width is None
    assert drawing.height is None

    ctx.undo_stack.redo()
    assert drawing.width == 120
    assert drawing.height == 80

    # Explicit old (live preview mutated model from None -> 200x150 before commit)
    drawing.width = 200
    drawing.height = 150
    ctx.push_command(
        command=UpdateDrawingSizeCommand(
            context=ctx,
            drawing_id="crate",
            new_width=200,
            new_height=150,
            old_width=None,
            old_height=None,
            use_explicit_old=True,
        )
    )
    assert drawing.width == 200
    assert drawing.height == 150

    ctx.undo_stack.undo()
    assert drawing.width is None
    assert drawing.height is None

    # Reset 1:1 Native (explicit -> None)
    drawing.width = 90
    drawing.height = 45
    ctx.push_command(command=UpdateDrawingSizeCommand(context=ctx, drawing_id="crate", new_width=None, new_height=None))
    assert drawing.width is None
    assert drawing.height is None
    ctx.undo_stack.undo()
    assert drawing.width == 90
    assert drawing.height == 45


def test_update_drawing_speed_command_redo_undo() -> None:
    """UpdateDrawingSpeedCommand supports undo/redo with explicit pre-preview origins."""
    ctx = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="cloud",
        image="objects/cloud.png",
        width=64,
        height=32,
        speed=100.0,
        movement=PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0)]),
    )
    ctx.scene.scenery.drawings = [drawing]

    # Explicit old_speed (live preview mutated model to 200.0 before commit)
    drawing.speed = 200.0
    ctx.push_command(
        command=UpdateDrawingSpeedCommand(context=ctx, drawing_id="cloud", new_speed=200.0, old_speed=100.0)
    )
    assert drawing.speed == 200.0
    ctx.undo_stack.undo()
    assert drawing.speed == 100.0
    ctx.undo_stack.redo()
    assert drawing.speed == 200.0


def test_update_drawing_asset_command_supports_animated_sprite() -> None:
    """UpdateDrawingAssetCommand updates and reverts image manifest path on AnimatedSpriteDrawingModel."""
    ctx = DocumentContext()
    npc = AnimatedSpriteDrawingModel(
        id="npc",
        image="sprites/npc_v1.yaml",
        movement=PatrolMovementConfig(waypoints=[PixelPoint(x=10, y=10)]),
    )
    ctx.scene.scenery.drawings = [npc]

    ctx.push_command(command=UpdateDrawingAssetCommand(context=ctx, drawing_id="npc", new_image="sprites/npc_v2.yaml"))
    assert npc.image == "sprites/npc_v2.yaml"

    ctx.undo_stack.undo()
    assert npc.image == "sprites/npc_v1.yaml"

    ctx.undo_stack.redo()
    assert npc.image == "sprites/npc_v2.yaml"
