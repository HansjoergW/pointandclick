"""Tests for AnimatedDrawing strategy."""

import json
from pathlib import Path

import pytest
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
