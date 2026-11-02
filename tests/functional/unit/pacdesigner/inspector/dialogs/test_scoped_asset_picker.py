"""Unit tests for ScopedAssetPicker and ThumbnailCache."""

from pathlib import Path

import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.inspector.dialogs.thumbnail_cache import ThumbnailCache
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-002", hash="9702d")
def test_thumbnail_cache_generation(tmp_path: Path, qapp: QApplication) -> None:
    """Test generating and caching thumbnails from image files."""
    img_path = tmp_path / "test_img.png"
    img = QImage(200, 100, QImage.Format.Format_RGB32)
    img.fill(0xFF0000)
    img.save(str(img_path))

    cache = ThumbnailCache(max_size=64)
    pix = cache.get_thumbnail(file_path=img_path)
    assert not pix.isNull()
    assert pix.width() <= 64
    assert pix.height() <= 64

    # Cached retrieval
    pix2 = cache.get_thumbnail(file_path=img_path)
    assert pix2 == pix

    icon = cache.get_icon(file_path=img_path)
    assert not icon.isNull()


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-002", hash="9702d")
def test_scoped_asset_picker_lists_and_selects(tmp_path: Path, qapp: QApplication) -> None:
    """Test ScopedAssetPicker directory browsing and selection."""
    assets_dir = tmp_path / "assets" / "backgrounds"
    assets_dir.mkdir(parents=True)
    img1 = assets_dir / "bg1.png"
    img2 = assets_dir / "bg2.png"

    for p in (img1, img2):
        im = QImage(64, 64, QImage.Format.Format_RGB32)
        im.fill(0x00FF00)
        im.save(str(p))

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = ScopedAssetPicker(
        context=context,
        scope_dir="assets/backgrounds",
        current_asset="assets/backgrounds/bg2.png",
    )
    assert picker.get_selected_asset() == "assets/backgrounds/bg2.png"


def test_scoped_asset_picker_directory_switching(tmp_path: Path, qapp: QApplication) -> None:
    """Verify ScopedAssetPicker supports switching asset directories and selects assets outside initial scope."""
    bg_dir = tmp_path / "assets" / "backgrounds"
    spr_dir = tmp_path / "assets" / "sprites"
    bg_dir.mkdir(parents=True)
    spr_dir.mkdir(parents=True)

    im = QImage(64, 64, QImage.Format.Format_RGB32)
    im.fill(0x00FF00)
    im.save(str(bg_dir / "bg.png"))
    im.save(str(spr_dir / "anim.png"))

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = ScopedAssetPicker(
        context=context,
        scope_dir="assets/backgrounds",
    )
    # Check directory dropdown allows navigating across asset folders
    assert picker.current_scope_dir == "assets/backgrounds"
    picker.set_scope_dir(scope_dir="assets/sprites")
    assert picker.get_selected_asset() == "assets/sprites/anim.png"


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
def test_scoped_asset_picker_import_action(tmp_path: Path, qapp: QApplication) -> None:
    """Verify ScopedAssetPicker external import."""
    from unittest.mock import patch

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    scope = tmp_path / "assets" / "objects"
    scope.mkdir(parents=True, exist_ok=True)
    picker = ScopedAssetPicker(context=context, scope_dir="assets/objects")
    outside_file = tmp_path / "outside.png"
    outside_file.write_bytes(b"fake_image_bytes")
    with patch("PySide6.QtWidgets.QFileDialog.getOpenFileName", return_value=(str(outside_file), "Images (*.png)")):
        picker._on_import_clicked()
        assert (scope / "outside.png").exists()
