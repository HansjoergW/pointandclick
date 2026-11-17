"""Unit tests for animation preview widget."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage

from pacdesigner.dialogs.animation_preview_widget import AnimationPreviewWidget
from pacdesigner.dialogs.spritesheet_manifest import (
    AnimationClipData,
    SpriteSheetManifestData,
)


@pytest.fixture
def dummy_sheet_texture(tmp_path: Path) -> Path:
    """Create a dummy 128x128 image with colored quadrants."""
    img_path = tmp_path / "sheet.png"
    image = QImage(128, 128, QImage.Format.Format_RGBA8888)
    image.fill(QColor("blue"))
    image.save(str(img_path))
    return img_path


@pytest.mark.spec("F-DSN-INSPECTOR-007-C-006")
def test_animation_preview_widget_empty_state(qtbot: pytest.FixtureRequest) -> None:
    """Test preview widget default state without manifest."""
    widget = AnimationPreviewWidget()
    assert widget._manifest_data is None
    assert widget._current_clip is None
    assert not widget._timer.isActive()
    assert widget._play_button.isEnabled() is True  # default button state before load


@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-006", hash="91bca")
def test_animation_preview_widget_load_and_playback(qtbot: pytest.FixtureRequest, dummy_sheet_texture: Path) -> None:
    """Test loading a manifest, starting playback, switching clips, and pausing."""
    manifest = SpriteSheetManifestData(
        sprite_id="test_runner",
        image_rel_path="sheet.png",
        image_abs_path=dummy_sheet_texture,
        frame_width=32,
        frame_height=32,
        animations={
            "walk": AnimationClipData(
                name="walk",
                frames=[(0, 0), (1, 0), (2, 0)],
                fps=10.0,
                loop=True,
            ),
            "idle": AnimationClipData(
                name="idle",
                frames=[(0, 1)],
                fps=5.0,
                loop=True,
            ),
        },
    )

    widget = AnimationPreviewWidget()
    widget.load_manifest(manifest_data=manifest)

    # Initial state after loading
    assert widget._clip_combo.count() == 2
    assert widget._current_clip is not None
    assert widget._current_clip.name == "walk"
    assert widget._timer.isActive()
    assert widget._play_button.text() == "Pause"

    # Advance timer tick
    widget._on_timer_tick()
    assert widget._current_frame_index == 1
    widget._on_timer_tick()
    assert widget._current_frame_index == 2
    widget._on_timer_tick()
    assert widget._current_frame_index == 0

    # Pause playback
    widget._toggle_playback()
    assert not widget._timer.isActive()
    assert widget._play_button.text() == "Play"

    # Resume playback
    widget._toggle_playback()
    assert widget._timer.isActive()
    assert widget._play_button.text() == "Pause"

    # Switch clip via combo
    widget._clip_combo.setCurrentIndex(1)
    assert widget._current_clip.name == "idle"
    assert widget._current_frame_index == 0

    # Stop and cleanup
    widget.stop()
    assert not widget._timer.isActive()
