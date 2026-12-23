"""Unit tests for UpdateDrawingPerspectiveScalingCommand."""

from pacdesigner.commands.drawing_perspective_commands import UpdateDrawingPerspectiveScalingCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def test_update_drawing_perspective_scaling_command_custom_and_undo() -> None:
    """Custom override and undo restore previous perspective_scaling and inheritance flag."""
    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
        perspective_scaling=None,
        is_inheriting_perspective=True,
    )
    context.scene.scenery.drawings.append(drawing)

    custom = PerspectiveScalingModel(y_near=60, scale_near=0.9, y_far=200, scale_far=0.3)
    cmd = UpdateDrawingPerspectiveScalingCommand(
        context=context,
        drawing_id="rat",
        perspective_scaling=custom,
        clear_perspective_scaling=False,
        is_inheriting_perspective=True,
    )
    context.push_command(command=cmd)
    assert drawing.perspective_scaling == custom
    assert drawing.is_inheriting_perspective is True

    context.undo_stack.undo()
    assert drawing.perspective_scaling is None
    assert drawing.is_inheriting_perspective is True

    context.undo_stack.redo()
    assert drawing.perspective_scaling == custom


def test_update_drawing_perspective_scaling_command_disable_and_inherit() -> None:
    """Switching to disabled clears perspective_scaling and sets is_inheriting_perspective=False."""
    context = DocumentContext()
    initial = PerspectiveScalingModel(y_near=60, scale_near=0.9, y_far=200, scale_far=0.3)
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
        perspective_scaling=initial,
        is_inheriting_perspective=True,
    )
    context.scene.scenery.drawings.append(drawing)

    cmd_disable = UpdateDrawingPerspectiveScalingCommand(
        context=context,
        drawing_id="rat",
        perspective_scaling=None,
        clear_perspective_scaling=True,
        is_inheriting_perspective=False,
    )
    context.push_command(command=cmd_disable)
    assert drawing.perspective_scaling is None
    assert drawing.is_inheriting_perspective is False

    context.undo_stack.undo()
    assert drawing.perspective_scaling == initial
    assert drawing.is_inheriting_perspective is True

    context.undo_stack.redo()
    assert drawing.perspective_scaling is None
    assert drawing.is_inheriting_perspective is False
