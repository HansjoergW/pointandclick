"""AudioInspector configuring background music and ambience audio channels."""

import shiboken6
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
from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox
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

        self._path_edits: dict[str, QLineEdit] = {}
        self._sliders: dict[str, QSlider] = {}
        self._spins: dict[str, QDoubleSpinBox] = {}
        self._loops: dict[str, QCheckBox] = {}
        self._fades: dict[str, QDoubleSpinBox] = {}

        self._layout = QVBoxLayout(self)
        self._music_group = self._create_channel_group(title="Background Music (BGM)", channel="music")
        self._ambience_group = self._create_channel_group(title="Ambience", channel="ambience")

        self._layout.addWidget(self._music_group)
        self._layout.addWidget(self._ambience_group)
        self._layout.addStretch()

        # Attribute aliases for tests
        self._music_path_edit = self._path_edits["music"]
        self._ambience_path_edit = self._path_edits["ambience"]
        self._music_spin = self._spins["music"]
        self._ambience_spin = self._spins["ambience"]
        self._music_slider = self._sliders["music"]
        self._ambience_slider = self._sliders["ambience"]
        self._music_loop = self._loops["music"]
        self._ambience_loop = self._loops["ambience"]
        self._music_fade = self._fades["music"]
        self._ambience_fade = self._fades["ambience"]

        self.refresh()

    def _create_channel_group(self, *, title: str, channel: str) -> QGroupBox:
        """Create configuration box for a track channel."""
        box = QGroupBox(title, self)
        form = QFormLayout(box)

        path_edit = QLineEdit(box)
        path_edit.setReadOnly(True)
        self._path_edits[channel] = path_edit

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
        spin = InspectorDoubleSpinBox(parent=box)
        spin.setRange(0.0, 1.0)
        spin.setSingleStep(0.05)

        self._sliders[channel] = slider
        self._spins[channel] = spin

        slider.valueChanged.connect(self._make_slider_sync(channel=channel))
        spin.valueChanged.connect(self._make_spin_sync(channel=channel))
        spin.valueChanged.connect(lambda _: self._on_param_changed(channel=channel))

        vol_layout.addWidget(slider)
        vol_layout.addWidget(spin)
        form.addRow("Volume:", vol_layout)

        # Loop checkbox
        loop_chk = QCheckBox("Loop playback continuously", box)
        loop_chk.stateChanged.connect(lambda _: self._on_param_changed(channel=channel))
        self._loops[channel] = loop_chk
        form.addRow("Looping:", loop_chk)

        # Fade in spinbox
        fade_spin = InspectorDoubleSpinBox(parent=box)
        fade_spin.setRange(0.0, 30.0)
        fade_spin.setSingleStep(0.5)
        fade_spin.setSuffix(" s")
        fade_spin.valueChanged.connect(lambda _: self._on_param_changed(channel=channel))
        self._fades[channel] = fade_spin
        form.addRow("Fade-In Duration:", fade_spin)

        return box

    def _make_slider_sync(self, *, channel: str):
        """Sync spin value from slider without positional lambda call."""

        def _sync(*, val: int) -> None:
            self._spins[channel].setValue(val / 100.0)

        return lambda v: _sync(val=v)

    def _make_spin_sync(self, *, channel: str):
        """Sync slider value from spin without positional lambda call."""

        def _sync(*, val: float) -> None:
            self._sliders[channel].setValue(int(val * 100))

        return lambda v: _sync(val=v)

    def refresh(self) -> None:
        """Update fields from active scene audio model."""
        if not shiboken6.isValid(self):
            return
        audio = self._context.scene.audio
        self._refresh_channel(channel="music", track=audio.music if audio else None)
        self._refresh_channel(channel="ambience", track=audio.ambience if audio else None)

    def _refresh_channel(self, *, channel: str, track: SceneAudioTrackModel | str | None) -> None:
        """Populate controls for a channel."""
        path_edit = self._path_edits[channel]
        spin = self._spins[channel]
        slider = self._sliders[channel]
        loop_chk = self._loops[channel]
        fade_spin = self._fades[channel]

        if track is None:
            path_edit.setText("(None)")
            spin.blockSignals(True)
            spin.setValue(1.0)
            spin.blockSignals(False)
            slider.blockSignals(True)
            slider.setValue(100)
            slider.blockSignals(False)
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
            slider.blockSignals(True)
            slider.setValue(100)
            slider.blockSignals(False)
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
            slider.blockSignals(True)
            slider.setValue(int(track.volume * 100))
            slider.blockSignals(False)
            loop_chk.blockSignals(True)
            loop_chk.setChecked(track.loop)
            loop_chk.blockSignals(False)
            fade_spin.blockSignals(True)
            fade_spin.setValue(track.fade_in_sec)
            fade_spin.blockSignals(False)

    def _on_browse_audio(self, *, channel: str) -> None:
        """Open audio preview picker."""
        path_edit = self._path_edits[channel]
        current = path_edit.text() if path_edit.text() != "(None)" else None
        dlg = AudioPreviewPicker(
            context=self._context,
            scope_dir=f"assets/shared/audio/{channel}",
            current_asset=current,
            scene_bundle_dir=self._context.scene_bundle_dir,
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
        path_edit = self._path_edits[channel]
        current_file = path_edit.text()
        if current_file and current_file != "(None)":
            self._update_channel_model(channel=channel, new_file=current_file)

    def _update_channel_model(self, *, channel: str, new_file: str | None) -> None:
        """Dispatch undo command updating scene audio."""
        existing = self._context.scene.audio or SceneAudioConfig()
        new_audio = existing.model_copy(deep=True)

        spin = self._spins[channel]
        loop_chk = self._loops[channel]
        fade_spin = self._fades[channel]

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
