"""Tests for AnimatedDrawing strategy."""

import json
from pathlib import Path

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QImage

from pacdesigner.canvaspane.drawing.animated_drawing import AnimatedDrawing
from pacdesigner.canvaspane.protocols import Drawing
from pacframework.core.navigation.geometry import BoundingBox, Point


@pytest.fixture
def dummy_sprite_manifest(tmp_path: Path) -> Path:
    """Creates a temporary sprite sheet PNG and manifest JSON."""
    img_path = tmp_path / "sheet.png"
    # Create 64x32 image (two 32x32 frames side by side)
    img = QImage(64, 32, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 255, 0))  # Green sheet
    img.save(str(img_path))

    manifest_path = tmp_path / "sprite.json"
    manifest_data = {
        "sprite_id": "test_npc",
        "image": "sheet.png",
        "frame_size": {"width": 32, "height": 32},
        "animations": {
            "idle": {
                "frames": [0],
                "fps": 5.0,
            }
        },
    }
    manifest_path.write_text(json.dumps(manifest_data), encoding="utf-8")
    return manifest_path


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_implements_protocol() -> None:
    """Verifies AnimatedDrawing implements Drawing protocol."""
    drawing = AnimatedDrawing()
    assert isinstance(drawing, Drawing)


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_frame_zero_extraction(qapp: object, dummy_sprite_manifest: Path) -> None:
    """Verifies frame 0 preview extraction from manifest."""
    box = BoundingBox(
        bottom_left=Point(x=200.0, y=100.0),
        top_right=Point(x=232.0, y=132.0),
    )
    drawing = AnimatedDrawing(
        manifest_path=dummy_sprite_manifest,
        drawbox=box,
        frame_index=0,
    )

    pos = drawing.compute_ground_position()
    assert pos.x == 216.0
    assert pos.y == 100.0

    pix = drawing.get_pixmap()
    assert pix is not None
    assert pix.width() == 32
    assert pix.height() == 32


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_missing_manifest_returns_none(tmp_path: Path) -> None:
    """Verifies missing manifest file gracefully returns None."""
    drawing = AnimatedDrawing(manifest_path=tmp_path / "nonexistent.json")
    assert drawing.get_pixmap() is None
    assert drawing.compute_ground_position() == Point(x=0.0, y=0.0)
    assert drawing.get_bounding_rect() == QRectF(0.0, 0.0, 0.0, 0.0)


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_properties_and_bounding_rect(qapp: object, dummy_sprite_manifest: Path) -> None:
    """Verifies property accessors, caching, and bounding rect calculation."""
    box = BoundingBox(
        bottom_left=Point(x=10.0, y=20.0),
        top_right=Point(x=50.0, y=70.0),
    )
    drawing = AnimatedDrawing(
        manifest_path=dummy_sprite_manifest,
        drawbox=box,
        draw_shadow=True,
        render_y_offset=15.0,
        ground_offset=5.0,
        frame_index=1,
    )

    assert drawing.draw_shadow is True
    assert drawing.render_y_offset == 15.0
    assert drawing.ground_offset == 5.0
    assert drawing.drawbox == box
    assert drawing.manifest_path == dummy_sprite_manifest
    assert drawing.frame_index == 1

    rect = drawing.get_bounding_rect()
    assert rect == QRectF(10.0, 20.0, 40.0, 50.0)

    # Calling get_pixmap twice exercises caching
    pix1 = drawing.get_pixmap()
    pix2 = drawing.get_pixmap()
    assert pix1 is pix2


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_fallback_bounding_rect(qapp: object, dummy_sprite_manifest: Path) -> None:
    """Verifies bounding rect derives from pixmap when drawbox is None."""
    drawing = AnimatedDrawing(manifest_path=dummy_sprite_manifest)
    rect = drawing.get_bounding_rect()
    assert rect == QRectF(0.0, 0.0, 32.0, 32.0)


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_animated_drawing_lpc_manifest_extraction(qapp: object, tmp_path: Path) -> None:
    """Verifies LPC sprite manifest extracts 64x64 frame from loop animation (row 10, col 0)."""
    # Create an LPC-sized dummy sheet
    sheet_path = tmp_path / "dummy_lpc_sheet.png"
    img = QImage(64, 768, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 255))
    img.save(str(sheet_path))

    manifest_path = tmp_path / "dummy_lpc.yaml"
    manifest_data = {
        "sprite_id": "dummy_lpc",
        "image": "dummy_lpc_sheet.png",
        "frame_size": {"width": 64, "height": 64},
        "animations": {
            "idle_south": {"frames": [[0, 10]], "fps": 1.0},
            "loop": {"frames": [[0, 10], [0, 11], [0, 8], [0, 9]], "fps": 2.0},
        },
    }
    manifest_path.write_text(json.dumps(manifest_data), encoding="utf-8")

    drawing = AnimatedDrawing(manifest_path=manifest_path)
    pix = drawing.get_pixmap()
    assert pix is not None
    assert pix.width() == 64
    assert pix.height() == 64
