"""Unit tests for LpcPreviewWidget."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from pytestqt.qtbot import QtBot

from pacdesigner.sprite_creator.preview_widget import LpcPreviewWidget


class TestLpcPreviewWidget:
    """Tests for LpcPreviewWidget in-memory compositing and playback."""

    def test_defaults_to_loop_and_composites_layers(self, qtbot: QtBot, tmp_path: Path) -> None:
        """Preview defaults to 'loop' and composites a 832x1344 sheet in memory."""
        sheet = QPixmap(832, 1344)
        sheet.fill(Qt.GlobalColor.red)
        png_path = tmp_path / "body.png"
        sheet.save(str(png_path))

        widget = LpcPreviewWidget()
        qtbot.addWidget(widget)

        assert widget._anim_combo.currentText() == "loop"
        widget.set_layers(layer_files=[png_path])
        assert not widget._canvas_label.pixmap().isNull()

    def test_toggle_playback_updates_button_text(self, qtbot: QtBot) -> None:
        """Toggling playback switches between Pause and Play."""
        widget = LpcPreviewWidget()
        qtbot.addWidget(widget)
        assert widget._play_btn.text() == "Pause"
        widget.toggle_playback()
        assert widget._play_btn.text() == "Play"
