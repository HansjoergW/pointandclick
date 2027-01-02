"""Unit tests for StationaryMovementSection live canvas preview and undoable commands."""

from __future__ import annotations

from pacdesigner.inspector.movement.stationary_section import StationaryMovementSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def _create_stationary_context() -> tuple[DocumentContext, AnimatedSpriteDrawingModel]:
    ctx = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="torch",
        image="sprites/torch.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=80), action="loop", fps=8.0),
    )
    ctx.scene.scenery.drawings = [drawing]
    return ctx, drawing


def test_stationary_section_live_preview_and_atomic_undo(qapp: object) -> None:
    """Verify stationary position and FPS spinboxes preview live and commit via context.push_command."""
    ctx, drawing = _create_stationary_context()
    section = StationaryMovementSection(drawing_id="torch", context=ctx)
    changed: list[str] = []
    ctx.drawing_changed.connect(changed.append)

    assert ctx.undo_stack.count() == 0
    section._x_spin.setValue(160)
    assert isinstance(drawing.movement, StationaryMovementConfig)
    assert drawing.movement.position == PixelPoint(x=160, y=80)
    assert "torch" in changed
    assert ctx.undo_stack.count() == 0

    section._x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert drawing.movement.position == PixelPoint(x=100, y=80)
    ctx.undo_stack.redo()
    assert drawing.movement.position == PixelPoint(x=160, y=80)

    changed.clear()
    section._fps_spin.setValue(15.0)
    assert drawing.movement.fps == 15.0
    assert "torch" in changed
    assert ctx.undo_stack.count() == 1

    section._fps_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 2
    ctx.undo_stack.undo()
    assert drawing.movement.fps == 8.0
