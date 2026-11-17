"""Unit tests for scoped spritesheet picker dialog."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QDialog

from pacdesigner.dialogs.spritesheet_picker import SpriteSheetPicker


@pytest.fixture
def mock_sprites_project(tmp_path: Path) -> MagicMock:
    """Create project structure with mock spritesheet YAMLs and images."""
    sprites_dir = tmp_path / "assets" / "sprites" / "animals"
    sprites_dir.mkdir(parents=True)

    # Image
    img_file = sprites_dir / "rat.png"
    img = QImage(64, 64, QImage.Format.Format_RGBA8888)
    img.fill(QColor("gray"))
    img.save(str(img_file))

    # Manifest
    yaml_file = sprites_dir / "rat.yaml"
    yaml_file.write_text(
        """
sprite_id: rat
image: rat.png
frame_size:
  width: 32
  height: 32
animations:
  walk:
    frames:
      - [0, 0]
      - [1, 0]
    fps: 8.0
    loop: true
""",
        encoding="utf-8",
    )

    ctx = MagicMock()
    ctx.project_root = tmp_path
    return ctx


@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-004", hash="e1091")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-005", hash="f21a2")
@pytest.mark.spec("F-DSN-INSPECTOR-007-C-004", "F-DSN-INSPECTOR-007-C-005")
def test_spritesheet_picker_discovery_and_selection(
    qtbot: pytest.FixtureRequest, mock_sprites_project: MagicMock
) -> None:
    """Test discovering spritesheet YAMLs, thumbnail generation, and item selection."""
    dlg = SpriteSheetPicker(
        context=mock_sprites_project,
        current_asset=None,
    )

    # Verify discovered items
    assert dlg._list_widget.count() == 1
    item = dlg._list_widget.item(0)
    assert item is not None
    assert item.text() == "rat.yaml"
    selected_asset = dlg.get_selected_asset()
    assert selected_asset is not None
    assert "assets/sprites/animals/rat.yaml" in selected_asset
    assert not item.icon().isNull()

    # Verify preview widget loaded the manifest
    assert dlg._preview_widget._manifest_data is not None
    assert dlg._preview_widget._manifest_data.sprite_id == "rat"

    # Dialog acceptance stops timer
    dlg.accept()
    assert dlg.result() == QDialog.DialogCode.Accepted
    assert not dlg._preview_widget._timer.isActive()
