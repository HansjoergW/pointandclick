"""Unit tests for AudioPreviewPicker dialog."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-003", hash="a890f")
def test_audio_preview_picker_lists_and_selects(tmp_path: Path, qapp: QApplication) -> None:
    """Test AudioPreviewPicker lists audio tracks and maintains current selection."""
    audio_dir = tmp_path / "assets" / "audio"
    audio_dir.mkdir(parents=True)
    track1 = audio_dir / "theme.ogg"
    track2 = audio_dir / "ambient.wav"

    track1.write_bytes(b"OggS_fake_audio_bytes")
    track2.write_bytes(b"RIFF_fake_audio_bytes")

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = AudioPreviewPicker(
        context=context,
        scope_dir="assets/audio",
        current_asset="assets/audio/theme.ogg",
    )
    assert picker.get_selected_asset() == "assets/audio/theme.ogg"

    # Toggle play/stop safely in headless test
    picker._toggle_playback()
    picker._stop_playback()


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-003", hash="a890f")
def test_audio_preview_picker_audition_and_import(tmp_path: Path, qapp: QApplication) -> None:
    """Verify AudioPreviewPicker audition play/stop and file import."""
    from unittest.mock import patch

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    audio_dir = tmp_path / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    (audio_dir / "track.ogg").write_bytes(b"")
    picker = AudioPreviewPicker(context=context, scope_dir="assets/audio")
    picker._audio_list.setCurrentRow(0)
    picker._toggle_playback()
    picker._toggle_playback()
    outside_audio = tmp_path / "imported.ogg"
    outside_audio.write_bytes(b"sound")
    with patch("PySide6.QtWidgets.QFileDialog.getOpenFileName", return_value=(str(outside_audio), "Audio (*.ogg)")):
        picker._on_import_clicked()
        assert (audio_dir / "imported.ogg").exists()
