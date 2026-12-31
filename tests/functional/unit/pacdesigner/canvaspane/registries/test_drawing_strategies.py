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


def test_project_static_image_drawing_elevation_shifts_visual_not_ground_anchor(qapp: object) -> None:
    """Verify elevation shifts static image visual rect upward while keeping scene_ground_y fixed."""
    context = DocumentContext()
    model = StaticImageDrawingModel(
        id="sign_1",
        type="static_img_object",
        image="assets/objects/sign.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=120, y=90)),
        anchor_offset_y=8,
        elevation=30,
    )

    element = project_static_image_drawing(
        config=model,
        context=context,
        drawing_id="sign_1",
        scene_height=480.0,
        layer_visible=True,
    )

    # Ground anchor cross stays at bottom_left.y + anchor_offset_y = 58.0 (unaffected by elevation)
    assert element.scene_ground_y == pytest.approx(58.0)
    # Visual drawbox rect shifts upward by +30 in scene Y -> Qt top-left Y = 480 - (50 + 30) - 40 = 360.0
    assert element.drawbox_rect is not None
    assert element.drawbox_rect.y() == pytest.approx(360.0)
    assert element.drawing.get_bounding_rect().y() == pytest.approx(80.0)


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


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_project_animated_sprite_drawing_inherits_manifest_defaults_and_overrides(qapp: object, tmp_path: Path) -> None:
    """project_animated_sprite_drawing resolves manifest defaults and explicit scene overrides."""
    from pacdesigner.canvaspane.drawing.animated_drawing import AnimatedDrawing
    from pacdesigner.canvaspane.registries.drawing_strategies import project_animated_sprite_drawing
    from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    sprites_dir = tmp_path / "assets" / "shared" / "sprites" / "bat"
    sprites_dir.mkdir(parents=True)
    (sprites_dir / "bat.yaml").write_text(
        "sprite_id: bat\n"
        "image: bat.png\n"
        "frame_size:\n  width: 32\n  height: 32\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 8\n  elevation: 90\n",
        encoding="utf-8",
        newline="\n",
    )

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    inherited = AnimatedSpriteDrawingModel(
        id="bat_1",
        image="shared/sprites/bat/bat.yaml",
        movement=StationaryMovementConfig(type="stationary", position=PixelPoint(x=200, y=100)),
    )
    elem_inherited = project_animated_sprite_drawing(
        config=inherited,
        context=context,
        drawing_id="bat_1",
        scene_height=480.0,
        layer_visible=True,
    )
    assert isinstance(elem_inherited.drawing, AnimatedDrawing)
    assert elem_inherited.drawing.draw_shadow is True
    assert elem_inherited.drawing.anchor_offset_y == 8.0
    assert elem_inherited.drawing.elevation == 90.0

    overridden = AnimatedSpriteDrawingModel(
        id="bat_2",
        image="shared/sprites/bat/bat.yaml",
        movement=StationaryMovementConfig(type="stationary", position=PixelPoint(x=200, y=100)),
        draw_shadow=False,
        anchor_offset_y=0,
        elevation=15,
    )
    elem_override = project_animated_sprite_drawing(
        config=overridden,
        context=context,
        drawing_id="bat_2",
        scene_height=480.0,
        layer_visible=True,
    )
    assert isinstance(elem_override.drawing, AnimatedDrawing)
    assert elem_override.drawing.draw_shadow is False
    assert elem_override.drawing.anchor_offset_y == 0.0
    assert elem_override.drawing.elevation == 15.0
