"""Targeted unit tests for DrawingVisualSection."""

from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QSpinBox
from pytestqt.qtbot import QtBot

from pacdesigner.inspector.drawing_visual_section import DrawingVisualSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-006", hash="01b5d")
@pytest.mark.spec("F-DSN-INSPECTOR-007-C-007")
def test_drawing_visual_section_drawbox_and_aspect(tmp_path: Path, qapp: QApplication) -> None:
    """Verify drawbox coordinate mutation and aspect ratio calculations."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    drawing = StaticImageDrawingModel(
        id="signpost",
        image="assets/objects/sign.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=20), top_right=PixelPoint(x=50, y=100)),
        ground_offset=5,
    )
    context.scene.scenery.drawings = [drawing]

    section = DrawingVisualSection(drawing_id="signpost", context=context)
    assert isinstance(section._x1_spin, QSpinBox)
    assert isinstance(section._y1_spin, QSpinBox)
    assert isinstance(section._x2_spin, QSpinBox)
    assert isinstance(section._y2_spin, QSpinBox)
    assert isinstance(section._ground_offset_spin, QSpinBox)
    assert isinstance(section._scale_spin, QDoubleSpinBox)
    assert isinstance(section._speed_spin, QDoubleSpinBox)

    section.refresh(
        image_text="assets/objects/sign.png",
        is_static=True,
        drawbox=[10, 20, 50, 100],
        ground_offset=5,
    )

    # Change X and Y values
    section._x1_spin.setValue(15)
    section._y1_spin.setValue(25)
    section._x2_spin.setValue(60)
    section._y2_spin.setValue(110)
    assert context.is_dirty

    # Lock aspect ratio and change
    section._aspect_lock_chk.setChecked(True)
    section._on_drawbox_x_changed()
    section._on_drawbox_y_changed()

    # Ground offset
    section._ground_offset_spin.setValue(12)
    assert drawing.ground_offset == 12

    # Browse asset
    with (
        patch("pacdesigner.dialogs.scoped_asset_picker.ScopedAssetPicker.exec", return_value=1),
        patch(
            "pacdesigner.dialogs.scoped_asset_picker.ScopedAssetPicker.get_selected_asset",
            return_value="assets/objects/new_sign.png",
        ),
    ):
        section._on_browse_asset()
        assert drawing.image == "assets/objects/new_sign.png"


def test_drawing_visual_section_dynamic_properties(tmp_path: Path, qapp: QApplication) -> None:
    """Verify DrawingVisualSection populates and commits dynamic drawing attributes."""
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    drawing = AnimatedSpriteDrawingModel(
        id="animated_npc",
        image="assets/sprites/npc.yaml",
        scale=1.5,
        speed=60.0,
        draw_shadow=True,
        ground_offset=-5,
        movement={"type": "stationary", "position": [100, 200]},
    )
    context.scene.scenery.drawings = [drawing]

    section = DrawingVisualSection(drawing_id="animated_npc", context=context)
    section.refresh(
        image_text="assets/sprites/npc.yaml",
        is_static=False,
        drawbox=None,
        ground_offset=-5,
        scale=1.5,
        speed=60.0,
        draw_shadow=True,
    )

    assert not section._scale_spin.isHidden()
    assert not section._speed_spin.isHidden()
    assert not section._draw_shadow_chk.isHidden()
    assert section._scale_spin.value() == 1.5
    assert section._speed_spin.value() == 60.0
    assert section._draw_shadow_chk.isChecked() is True

    # Mutate values
    section._scale_spin.setValue(2.0)
    section._speed_spin.setValue(80.0)
    section._draw_shadow_chk.setChecked(False)

    assert drawing.scale == 2.0
    assert drawing.speed == 80.0
    assert drawing.draw_shadow is False
    assert context.is_dirty is True


def test_create_sprite_button_visibility_and_auto_assign(qtbot: QtBot, tmp_path: Path) -> None:
    """Create Sprite button is visible only for animated drawables and auto-assigns exported YAML."""

    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    drawing = AnimatedSpriteDrawingModel(
        id="hero",
        type="animated_sprite",
        image="assets/sprites/old.yaml",
        movement={"type": "stationary", "position": [0.0, 0.0]},
    )
    context.scene.scenery.drawings.append(drawing)

    section = DrawingVisualSection(context=context, drawing_id="hero")
    qtbot.addWidget(section)

    section.refresh(image_text="assets/sprites/old.yaml", is_static=True, drawbox=[0, 0, 10, 10], ground_offset=0)
    assert section._create_sprite_btn.isHidden()

    section.refresh(image_text="assets/sprites/old.yaml", is_static=False, drawbox=None, ground_offset=0)
    assert not section._create_sprite_btn.isHidden()

    exported = tmp_path / "assets" / "sprites" / "hero_new.yaml"
    section._on_sprite_exported(manifest_path=exported)
    assert section._image_edit.text() == "assets/sprites/hero_new.yaml"
    assert drawing.image == "assets/sprites/hero_new.yaml"
