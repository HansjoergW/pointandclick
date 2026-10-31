"""Unit tests for AudioInspector."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.environment.audio_inspector import AudioInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneAudioConfig, SceneAudioTrackModel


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
    assert inspector._music_loop.isChecked()
    assert abs(inspector._music_fade.value() - 2.0) < 0.01
    assert inspector._ambience_path_edit.text() == "(None)"

