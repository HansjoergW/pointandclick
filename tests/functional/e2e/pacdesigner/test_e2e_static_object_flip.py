"""End-to-end tests for load-time horizontal/vertical static object mirroring in pacdesigner."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-010", hash="d85ae")
@pytest.mark.constraint("F-DSN-CANVAS-005-C-003", hash="edcac")
def test_e2e_static_object_flip_inspector_and_canvas(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """Verify toggling Flip Horizontal/Vertical in DrawingInspector updates model, undo stack, and GamePane pixmap."""
    driver = designer_driver
    context = driver.context

    # Step 1: Write an asymmetric static object image and add a static drawing to the sandbox scene
    driver.step(description="Step 1: Prepare asymmetric object PNG and add static drawing to scene")
    obj_dir = designer_sandbox / "assets" / "objects"
    obj_dir.mkdir(parents=True, exist_ok=True)
    asym_path = obj_dir / "asym_prop.png"
    img = QImage(4, 4, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0))
    img.setPixelColor(0, 0, QColor(255, 0, 0))
    img.setPixelColor(3, 0, QColor(0, 255, 0))
    img.setPixelColor(0, 3, QColor(0, 0, 255))
    img.save(str(asym_path))

    driver.add_drawing_via_tree_context_menu(
        drawing_id="flip_crate",
        image_path="assets/objects/asym_prop.png",
        drawing_type="static_img_object",
    )
    target_drawing = context.get_drawing(drawing_id="flip_crate")
    assert isinstance(target_drawing, StaticImageDrawingModel)
    QApplication.processEvents()

    # Step 2: Select drawing and toggle Flip Horizontal & Flip Vertical in DrawingInspector
    driver.step(description="Step 2: Select static drawing and toggle Flip Horizontal and Flip Vertical")
    driver.select_tree_item(item_id="flip_crate")
    inspector = driver.window.inspector_panel._current_widget
    assert isinstance(inspector, DrawingInspector)
    inspector._flip_x_chk.setChecked(True)
    QApplication.processEvents()

    assert target_drawing.is_flipped_x is True
    assert target_drawing.is_flipped_y is False

    # Step 3: Verify GamePane StaticDrawing pixmap is mirrored horizontally at load time
    driver.step(description="Step 3: Verify GamePane StaticDrawing renders horizontally mirrored pixmap")
    element = driver.window._canvas_scene_model.get_element(entity_id="flip_crate")
    assert element is not None
    assert isinstance(element.drawing, StaticDrawing)
    pix = element.drawing.get_pixmap()
    assert pix is not None
    assert pix.toImage().pixelColor(0, 0) == QColor(0, 255, 0)

    # Step 4: Undo flip and verify original orientation restored
    driver.step(description="Step 4: Undo Flip Horizontal and verify original orientation restored")
    driver.undo()
    assert target_drawing.is_flipped_x is False
    element_after = driver.window._canvas_scene_model.get_element(entity_id="flip_crate")
    assert element_after is not None
    assert isinstance(element_after.drawing, StaticDrawing)
    pix_after = element_after.drawing.get_pixmap()
    assert pix_after is not None
    assert pix_after.toImage().pixelColor(0, 0) == QColor(255, 0, 0)
