"""Unit tests for DrawingTransformWidget (Position, Width/Height px, synced Scale X/Y, Reset 1:1)."""

from __future__ import annotations

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage

from pacdesigner.inspector.drawing_transform_widget import DrawingTransformWidget
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def _create_image(path: Path, width: int, height: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(QColor(120, 180, 220))
    img.save(str(path))


def test_transform_widget_static_position_and_size_two_tier_undo(qapp: object, tmp_path: Path) -> None:
    """Verify two-tier live preview and atomic undo/redo for static Position and Width/Height."""
    _ = qapp
    _create_image(tmp_path / "assets" / "objects" / "crate.png", 100, 50)
    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    drawing = StaticImageDrawingModel(
        id="crate",
        image="objects/crate.png",
        position=PixelPoint(x=200, y=80),
        width=100,
        height=50,
    )
    ctx.scene.scenery.drawings = [drawing]

    widget = DrawingTransformWidget(drawing_id="crate", context=ctx)
    widget.refresh(
        image_text="objects/crate.png",
        is_static=True,
        position=drawing.position,
        base_width=drawing.width,
        base_height=drawing.height,
    )

    assert not widget._pos_row_widget.isHidden()
    assert widget.native_size == (100, 50)
    assert widget._width_spin.value() == 100
    assert widget._height_spin.value() == 50
    assert widget._scale_x_spin.value() == pytest.approx(1.0)
    assert widget._scale_y_spin.value() == pytest.approx(1.0)
    assert widget._aspect_lock_chk.isChecked() is True

    # Two-tier position edit: valueChanged previews live without pushing undo; editingFinished commits once
    widget._pos_x_spin.setValue(240)
    assert drawing.position.x == 240
    assert ctx.undo_stack.count() == 0
    widget._pos_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert drawing.position.x == 200

    # Aspect-locked width edit: 100 -> 200 updates height 50 -> 100 and Scale X/Y -> 2.0
    widget._width_spin.setValue(200)
    assert widget._height_spin.value() == 100
    assert widget._scale_x_spin.value() == pytest.approx(2.0)
    assert widget._scale_y_spin.value() == pytest.approx(2.0)
    assert drawing.width == 200
    assert drawing.height == 100
    assert ctx.undo_stack.count() == 1  # No push during preview

    widget._width_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1  # replaced undone position branch
    ctx.undo_stack.undo()
    assert drawing.width == 100
    assert drawing.height == 50


def test_transform_widget_unlocked_scale_and_reset_native(qapp: object, tmp_path: Path) -> None:
    """Verify unlocked Scale X/Y non-uniform sizing and Reset 1:1 Native clearing width/height to None."""
    _ = qapp
    _create_image(tmp_path / "assets" / "objects" / "sign.png", 80, 40)
    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    drawing = StaticImageDrawingModel(
        id="sign",
        image="objects/sign.png",
        position=PixelPoint(x=100, y=50),
        width=160,
        height=40,
    )
    ctx.scene.scenery.drawings = [drawing]

    widget = DrawingTransformWidget(drawing_id="sign", context=ctx)
    widget.refresh(
        image_text="objects/sign.png",
        is_static=True,
        position=drawing.position,
        base_width=drawing.width,
        base_height=drawing.height,
    )
    # Non-native aspect ratio (4:1 vs 2:1) initializes aspect lock OFF
    assert widget._aspect_lock_chk.isChecked() is False

    # Edit Scale Y independently: 1.0 -> 1.5 -> height=60, width stays 160
    widget._scale_y_spin.setValue(1.5)
    assert widget._width_spin.value() == 160
    assert widget._height_spin.value() == 60
    widget._scale_y_spin.editingFinished.emit()
    assert drawing.width == 160
    assert drawing.height == 60

    # Reset 1:1 Native clears width/height to None and supports undo
    widget._reset_native_btn.click()
    assert drawing.width is None
    assert drawing.height is None
    ctx.undo_stack.undo()
    assert drawing.width == 160
    assert drawing.height == 60


def test_transform_widget_hides_position_for_animated_sprite(qapp: object) -> None:
    """Verify Position row is hidden for movement-driven animated_sprite while Size/Scale remain visible."""
    _ = qapp
    ctx = DocumentContext()
    npc = AnimatedSpriteDrawingModel(
        id="npc_1",
        image="sprites/npc.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=50, y=50)),
    )
    ctx.scene.scenery.drawings = [npc]

    widget = DrawingTransformWidget(drawing_id="npc_1", context=ctx)
    widget.refresh(image_text="sprites/npc.yaml", is_static=False, position=None, base_width=None, base_height=None)
    assert widget._pos_row_widget.isHidden() is True
    assert widget._width_spin.isHidden() is False
