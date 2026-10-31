"""AudioInspector configuring background music and ambience audio channels."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.scene_property_commands import UpdateEnvironmentPropertyCommand
from pacdesigner.inspector.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneAudioConfig, SceneAudioTrackModel


class AudioInspector(QWidget):
    """Property editor for scene music and ambience tracks."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize AudioInspector.

        Args:
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context

        self._layout = QVBoxLayout(self)
        self._music_group = self._create_channel_group(title="Background Music (BGM)", channel="music")
        self._ambience_group = self._create_channel_group(title="Ambience", channel="ambience")

        self._layout.addWidget(self._music_group)
        self._layout.addWidget(self._ambience_group)
        self._layout.addStretch()

        self.refresh()

    def _create_channel_group(self, *, title: str, channel: str) -> QGroupBox:
        """Create configuration box for a track channel."""
        box = QGroupBox(title, self)
        form = QFormLayout(box)

        path_edit = QLineEdit(box)
        path_edit.setReadOnly(True)
        setattr(self, f"_{channel}_path_edit", path_edit)

        browse_btn = QPushButton("Browse Track...", box)
        browse_btn.clicked.connect(lambda: self._on_browse_audio(channel=channel))

        clear_btn = QPushButton("Clear", box)
        clear_btn.clicked.connect(lambda: self._on_clear_channel(channel=channel))

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(path_edit)
        btn_layout.addWidget(browse_btn)
        btn_layout.addWidget(clear_btn)
        form.addRow("Track File:", btn_layout)

        # Volume slider and spinbox
        vol_layout = QHBoxLayout()
        slider = QSlider(Qt.Orientation.Horizontal, box)
        slider.setRange(0, 100)
        spin = QDoubleSpinBox(box)
        spin.setRange(0.0, 1.0)
        spin.setSingleStep(0.05)

        slider.valueChanged.connect(lambda val: spin.setValue(val / 100.0))
        spin.valueChanged.connect(lambda val: slider.setValue(int(val * 100)))
        spin.valueChanged.connect(lambda _: self._on_param_changed(channel=channel))

        setattr(self, f"_{channel}_slider", slider)
        setattr(self, f"_{channel}_spin", spin)
        vol_layout.addWidget(slider)
        vol_layout.addWidget(spin)
        form.addRow("Volume:", vol_layout)

        # Loop checkbox
        loop_chk = QCheckBox("Loop playback continuously", box)
        loop_chk.stateChanged.connect(lambda _: self._on_param_changed(channel=channel))
        setattr(self, f"_{channel}_loop", loop_chk)
        form.addRow("Looping:", loop_chk)

        # Fade in spinbox
        fade_spin = QDoubleSpinBox(box)
        fade_spin.setRange(0.0, 30.0)
        fade_spin.setSingleStep(0.5)
        fade_spin.setSuffix(" s")
        fade_spin.valueChanged.connect(lambda _: self._on_param_changed(channel=channel))
        setattr(self, f"_{channel}_fade", fade_spin)
        form.addRow("Fade-In Duration:", fade_spin)

        return box

    def refresh(self) -> None:
        """Update fields from active scene audio model."""
        audio = self._context.scene.audio
        self._refresh_channel(channel="music", track=audio.music if audio else None)
        self._refresh_channel(channel="ambience", track=audio.ambience if audio else None)

    def _refresh_channel(self, *, channel: str, track: SceneAudioTrackModel | str | None) -> None:
        """Populate controls for a channel."""
        path_edit: QLineEdit = getattr(self, f"_{channel}_path_edit")
        spin: QDoubleSpinBox = getattr(self, f"_{channel}_spin")
        loop_chk: QCheckBox = getattr(self, f"_{channel}_loop")
        fade_spin: QDoubleSpinBox = getattr(self, f"_{channel}_fade")

        if track is None:
            path_edit.setText("(None)")
            spin.blockSignals(True)
            spin.setValue(1.0)
            spin.blockSignals(False)
            loop_chk.blockSignals(True)
            loop_chk.setChecked(True)
            loop_chk.blockSignals(False)
            fade_spin.blockSignals(True)
            fade_spin.setValue(0.0)
            fade_spin.blockSignals(False)
        elif isinstance(track, str):
            path_edit.setText(track)
            spin.blockSignals(True)
            spin.setValue(1.0)
            spin.blockSignals(False)
            loop_chk.blockSignals(True)
            loop_chk.setChecked(True)
            loop_chk.blockSignals(False)
            fade_spin.blockSignals(True)
            fade_spin.setValue(0.0)
            fade_spin.blockSignals(False)
        else:
            path_edit.setText(track.file)
            spin.blockSignals(True)
            spin.setValue(track.volume)
            spin.blockSignals(False)
            loop_chk.blockSignals(True)
            loop_chk.setChecked(track.loop)
            loop_chk.blockSignals(False)
            fade_spin.blockSignals(True)
            fade_spin.setValue(track.fade_in_sec)
            fade_spin.blockSignals(False)

    def _on_browse_audio(self, *, channel: str) -> None:
        """Open audio preview picker."""
        path_edit: QLineEdit = getattr(self, f"_{channel}_path_edit")
        current = path_edit.text() if path_edit.text() != "(None)" else None
        dlg = AudioPreviewPicker(
            context=self._context,
            scope_dir="assets/audio",
            current_asset=current,
            parent=self,
        )
        if dlg.exec() == AudioPreviewPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._update_channel_model(channel=channel, new_file=selected)

    def _on_clear_channel(self, *, channel: str) -> None:
        """Clear audio track on channel."""
        self._update_channel_model(channel=channel, new_file=None)

    def _on_param_changed(self, *, channel: str) -> None:
        """Handle parameter spinbox / toggle changes."""
        path_edit: QLineEdit = getattr(self, f"_{channel}_path_edit")
        current_file = path_edit.text()
        if current_file and current_file != "(None)":
            self._update_channel_model(channel=channel, new_file=current_file)

    def _update_channel_model(self, *, channel: str, new_file: str | None) -> None:
        """Dispatch undo command updating scene audio."""
        existing = self._context.scene.audio or SceneAudioConfig()
        new_audio = existing.model_copy(deep=True)

        spin: QDoubleSpinBox = getattr(self, f"_{channel}_spin")
        loop_chk: QCheckBox = getattr(self, f"_{channel}_loop")
        fade_spin: QDoubleSpinBox = getattr(self, f"_{channel}_fade")

        if new_file:
            track = SceneAudioTrackModel(
                file=new_file,
                volume=spin.value(),
                loop=loop_chk.isChecked(),
                fade_in_sec=fade_spin.value(),
            )
            if channel == "music":
                new_audio.music = track
            else:
                new_audio.ambience = track
        else:
            if channel == "music":
                new_audio.music = None
            else:
                new_audio.ambience = None

        cmd = UpdateEnvironmentPropertyCommand(context=self._context, audio_config=new_audio)
        self._context.push_command(command=cmd)
        self.refresh()

