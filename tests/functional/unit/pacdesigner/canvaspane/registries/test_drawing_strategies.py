"""Unit tests for canvas drawing projection strategies including Object-Sheet sub-region parity."""

from pathlib import Path

import pytest
import yaml
from PySide6.QtGui import QColor, QImage

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.registries.drawing_strategies import project_static_image_drawing
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.constraint("F-DSN-CANVAS-008-C-014", hash="78394")
def test_project_static_image_drawing_resolves_object_sheet_subregion(qapp: object, tmp_path: Path) -> None:
    """Verify project_static_image_drawing resolves Object-Sheet Manifest regions onto StaticDrawing."""
    objects_dir = tmp_path / "assets" / "objects"
    objects_dir.mkdir(parents=True)

    sheet_png = objects_dir / "shop_sheet.png"
    img = QImage(64, 48, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 0, 0))
    img.save(str(sheet_png))

    manifest_path = objects_dir / "shop_sheet.yaml"
    manifest_path.write_text(
        yaml.safe_dump(
            {
                "sheet_id": "shop",
                "image": "shop_sheet.png",
                "objects": {"barrel": {"x": 8, "y": 4, "width": 20, "height": 16}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    model = StaticImageDrawingModel(
        id="barrel_1",
        type="static_img_object",
        image="assets/objects/shop_sheet.yaml",
        object_id="barrel",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=120, y=66)),
    )

    element = project_static_image_drawing(
        config=model,
        context=context,
        drawing_id="barrel_1",
        scene_height=480.0,
        layer_visible=True,
    )

    assert isinstance(element.drawing, StaticDrawing)
    assert element.drawing.image_path == sheet_png
    assert element.drawing.source_rect == (8, 4, 20, 16)
    pix = element.drawing.get_pixmap()
    assert pix is not None
    assert pix.width() == 20
    assert pix.height() == 16


@pytest.mark.constraint("F-DSN-CANVAS-008-C-014", hash="78394")
def test_project_static_image_drawing_invalid_object_id_falls_back_cleanly(qapp: object, tmp_path: Path) -> None:
    """Verify invalid object_id logs warning and falls back to None pixmap without raising."""
    objects_dir = tmp_path / "assets" / "objects"
    objects_dir.mkdir(parents=True)
    manifest_path = objects_dir / "shop_sheet.yaml"
    manifest_path.write_text(
        yaml.safe_dump({"sheet_id": "shop", "image": "missing.png", "objects": {}}, sort_keys=False),
        encoding="utf-8",
    )

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    model = StaticImageDrawingModel(
        id="bad_barrel",
        type="static_img_object",
        image="assets/objects/shop_sheet.yaml",
        object_id="unknown_id",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=20, y=20)),
    )

    element = project_static_image_drawing(
        config=model,
        context=context,
        drawing_id="bad_barrel",
        scene_height=480.0,
        layer_visible=True,
    )

    assert isinstance(element.drawing, StaticDrawing)
    assert element.drawing.image_path is None
    assert element.drawing.source_rect is None
    assert element.drawing.get_pixmap() is None


@pytest.mark.constraint("F-DSN-CANVAS-008-C-014", hash="78394")
def test_project_moving_image_drawing_resolves_object_sheet_subregion(qapp: object, tmp_path: Path) -> None:
    """Verify MovingImageDrawingModel projects onto StaticDrawing with cropped Object-Sheet sub-region."""
    from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
    from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

    objects_dir = tmp_path / "assets" / "objects"
    objects_dir.mkdir(parents=True)
    sheet_png = objects_dir / "mover_sheet.png"
    img = QImage(64, 48, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 128, 255))
    img.save(str(sheet_png))

    (objects_dir / "mover_sheet.yaml").write_text(
        yaml.safe_dump(
            {
                "sheet_id": "mover_sheet",
                "image": "mover_sheet.png",
                "objects": {"cloud": {"x": 4, "y": 6, "width": 24, "height": 14}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    model = MovingImageDrawingModel(
        id="cloud_mover",
        type="moving_image",
        image="assets/objects/mover_sheet.yaml",
        object_id="cloud",
        width=24,
        height=14,
        movement=PatrolMovementConfig(type="patrol", waypoints=[PixelPoint(x=80, y=200), PixelPoint(x=200, y=200)]),
    )

    element = project_static_image_drawing(
        config=model,
        context=context,
        drawing_id="cloud_mover",
        scene_height=480.0,
        layer_visible=True,
    )

    assert isinstance(element.drawing, StaticDrawing)
    assert element.drawing.image_path == sheet_png
    assert element.drawing.source_rect == (4, 6, 24, 14)
    pix = element.drawing.get_pixmap()
    assert pix is not None
    assert (pix.width(), pix.height()) == (24, 14)
