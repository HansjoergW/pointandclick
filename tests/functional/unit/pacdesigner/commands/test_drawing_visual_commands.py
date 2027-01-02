"""Unit tests for drawing visual property commands (drawbox, scale, speed, sprite asset)."""

from __future__ import annotations

from pacdesigner.commands.drawing_commands import UpdateDrawingAssetCommand
from pacdesigner.commands.drawing_visual_commands import (
    UpdateDrawingDrawboxCommand,
    UpdateDrawingScaleCommand,
    UpdateDrawingSpeedCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_update_drawing_drawbox_command_redo_and_undo() -> None:
    """UpdateDrawingDrawboxCommand applies new drawbox and restores previous bounds on undo."""
    ctx = DocumentContext()
    orig_box = PixelBoundingBox(bottom_left=PixelPoint(x=10, y=20), top_right=PixelPoint(x=50, y=60))
    new_box = PixelBoundingBox(bottom_left=PixelPoint(x=15, y=25), top_right=PixelPoint(x=80, y=90))
    drawing = StaticImageDrawingModel(id="crate", image="objects/crate.png", drawbox=orig_box)
    ctx.scene.scenery.drawings = [drawing]

    changed: list[str] = []
    ctx.drawing_changed.connect(changed.append)

    cmd = UpdateDrawingDrawboxCommand(context=ctx, drawing_id="crate", new_drawbox=new_box)
    ctx.push_command(command=cmd)
    assert drawing.drawbox == new_box
    assert changed == ["crate"]

    ctx.undo_stack.undo()
    assert drawing.drawbox == orig_box
    assert changed == ["crate", "crate"]

    ctx.undo_stack.redo()
    assert drawing.drawbox == new_box


def test_update_drawing_drawbox_command_explicit_old_drawbox() -> None:
    """Explicit old_drawbox overrides live model value (supporting two-tier live preview)."""
    ctx = DocumentContext()
    orig_box = PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=40, y=40))
    preview_box = PixelBoundingBox(bottom_left=PixelPoint(x=20, y=20), top_right=PixelPoint(x=60, y=60))
    drawing = StaticImageDrawingModel(id="box", image="objects/box.png", drawbox=preview_box)
    ctx.scene.scenery.drawings = [drawing]

    cmd = UpdateDrawingDrawboxCommand(
        context=ctx,
        drawing_id="box",
        new_drawbox=preview_box,
        old_drawbox=orig_box,
    )
    ctx.push_command(command=cmd)
    assert drawing.drawbox == preview_box

    ctx.undo_stack.undo()
    assert drawing.drawbox == orig_box


def test_update_drawing_scale_and_speed_commands_redo_undo() -> None:
    """UpdateDrawingScaleCommand and UpdateDrawingSpeedCommand support undo/redo with explicit origins."""
    ctx = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="cloud",
        image="objects/cloud.png",
        scale=1.0,
        speed=100.0,
        movement=PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0)]),
    )
    ctx.scene.scenery.drawings = [drawing]

    ctx.push_command(command=UpdateDrawingScaleCommand(context=ctx, drawing_id="cloud", new_scale=2.25))
    assert drawing.scale == 2.25
    ctx.undo_stack.undo()
    assert drawing.scale == 1.0
    ctx.undo_stack.redo()
    assert drawing.scale == 2.25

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
