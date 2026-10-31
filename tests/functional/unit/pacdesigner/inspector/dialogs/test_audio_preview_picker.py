"""Unit tests for AudioPreviewPicker dialog."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.state.document_context import DocumentContext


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
