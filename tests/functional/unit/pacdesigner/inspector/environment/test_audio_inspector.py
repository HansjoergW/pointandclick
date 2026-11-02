"""Unit tests for AudioInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.environment.audio_inspector import AudioInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneAudioConfig, SceneAudioTrackModel


@pytest.mark.feature("F-DSN-INSPECTOR-008", hash="b391b")
@pytest.mark.constraint("F-DSN-INSPECTOR-008-C-002", hash="2f5e7")
def test_audio_inspector_refresh(tmp_path: Path, qapp: QApplication) -> None:
    """Test AudioInspector populates music and ambience track information."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.audio = SceneAudioConfig(
        music=SceneAudioTrackModel(file="assets/audio/bgm.ogg", volume=0.75, loop=True, fade_in_sec=2.0)
    )

    inspector = AudioInspector(context=context)
    assert inspector._music_path_edit.text() == "assets/audio/bgm.ogg"
    assert abs(inspector._music_spin.value() - 0.75) < 0.01
    assert inspector._music_slider.value() == 75
    assert inspector._music_loop.isChecked()
    assert abs(inspector._music_fade.value() - 2.0) < 0.01
    assert inspector._ambience_path_edit.text() == "(None)"


@pytest.mark.feature("F-DSN-INSPECTOR-008", hash="b391b")
@pytest.mark.constraint("F-DSN-INSPECTOR-008-C-002", hash="2f5e7")
def test_audio_inspector_clear_and_param_update(tmp_path: Path, qapp: QApplication) -> None:
    """Verify AudioInspector clear and param change."""
    from unittest.mock import patch

    from pacdesigner.inspector.dialogs.audio_preview_picker import AudioPreviewPicker

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    inspector = AudioInspector(context=context)
    inspector._music_path_edit.setText("assets/audio/song.ogg")
    inspector._on_param_changed(channel="music")
    assert context.scene.audio is not None
    inspector._on_clear_channel(channel="music")
    assert context.scene.audio.music is None
    with (
        patch.object(AudioPreviewPicker, "exec", return_value=AudioPreviewPicker.DialogCode.Accepted),
        patch.object(AudioPreviewPicker, "get_selected_asset", return_value="assets/audio/new.ogg"),
    ):
        inspector._on_browse_audio(channel="music")
        assert context.scene.audio.music.file == "assets/audio/new.ogg"
