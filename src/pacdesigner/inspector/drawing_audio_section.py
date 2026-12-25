"""DrawingAudioSection providing collapsible positional audio emitter controls for drawing models."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Literal, cast

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.drawing_audio_commands import UpdateDrawingAudioCommand
from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacframework.core.audio.models import AudioBus, AudioEmitterModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

_ATTENUATION_MODELS: tuple[Literal["linear", "smoothstep", "exponential"], ...] = (
    "linear",
    "smoothstep",
    "exponential",
)


class DrawingAudioSection(QWidget):
    """Collapsible card editing an AudioEmitterModel attached to a scenery drawing."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        on_remove: Callable[[], None] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize the drawing audio emitter inspector card.

        Args:
            drawing_id: Identifier of the parent drawing entity.
            context: Active DocumentContext managing the scene.
            on_remove: Optional callback invoked when the Remove button is clicked.
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context
        self._on_remove: Callable[[], None] | None = on_remove
        self._committed_snapshot: AudioEmitterModel | None = None
        self._is_previewing: bool = False

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)

        self._group_box = QGroupBox("Audio Emitter", self)
        self._form = QFormLayout(self._group_box)
        self._form.setContentsMargins(8, 8, 8, 8)

        self._build_identity_and_file_rows()
        self._build_volume_and_distance_rows()
        self._build_playback_rows()
        self._build_remove_row()

        self._layout.addWidget(self._group_box)

    def _build_identity_and_file_rows(self) -> None:
        """Create emitter ID, audio file picker, and bus selection rows."""
        self._id_edit = QLineEdit(self._group_box)
        self._id_edit.editingFinished.connect(self._commit_current_state)
        self._form.addRow("Emitter ID:", self._id_edit)

        self._file_edit = QLineEdit(self._group_box)
        self._file_edit.setReadOnly(True)
        self._browse_btn = QPushButton("Browse...", self._group_box)
        self._browse_btn.clicked.connect(self._on_browse_audio)
        self._clear_btn = QPushButton("Clear", self._group_box)
        self._clear_btn.clicked.connect(self._on_clear_audio)

        file_row = QHBoxLayout()
        file_row.addWidget(self._file_edit)
        file_row.addWidget(self._browse_btn)
        file_row.addWidget(self._clear_btn)
        self._form.addRow("Audio File:", file_row)

        self._bus_combo = QComboBox(self._group_box)
        for bus in AudioBus:
            self._bus_combo.addItem(bus.value)
        self._bus_combo.currentTextChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Bus:", self._bus_combo)

    def _build_volume_and_distance_rows(self) -> None:
        """Create volume slider/spinbox and distance attenuation spinboxes."""
        vol_layout = QHBoxLayout()
        self._volume_slider = QSlider(Qt.Orientation.Horizontal, self._group_box)
        self._volume_slider.setRange(0, 100)
        self._volume_spin = InspectorDoubleSpinBox(parent=self._group_box)
        self._volume_spin.setRange(0.0, 1.0)
        self._volume_spin.setSingleStep(0.05)

        self._volume_slider.valueChanged.connect(lambda val: self._on_volume_slider_changed(value=val))
        self._volume_slider.sliderReleased.connect(self._commit_current_state)
        self._volume_spin.valueChanged.connect(lambda val: self._on_volume_spin_changed(value=val))
        self._volume_spin.editingFinished.connect(self._commit_current_state)

        vol_layout.addWidget(self._volume_slider)
        vol_layout.addWidget(self._volume_spin)
        self._form.addRow("Volume:", vol_layout)

        self._min_distance_spin = InspectorSpinBox(parent=self._group_box)
        self._min_distance_spin.setRange(0, 10000)
        self._min_distance_spin.setSingleStep(10)
        self._min_distance_spin.setSuffix(" px")
        self._min_distance_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._min_distance_spin.editingFinished.connect(self._commit_current_state)
        self._form.addRow("Min Distance:", self._min_distance_spin)

        self._max_distance_spin = InspectorSpinBox(parent=self._group_box)
        self._max_distance_spin.setRange(1, 10000)
        self._max_distance_spin.setSingleStep(10)
        self._max_distance_spin.setSuffix(" px")
        self._max_distance_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._max_distance_spin.editingFinished.connect(self._commit_current_state)
        self._form.addRow("Max Distance:", self._max_distance_spin)

    def _build_playback_rows(self) -> None:
        """Create attenuation curve, looping, and stereo panning controls."""
        self._attenuation_combo = QComboBox(self._group_box)
        for model_name in _ATTENUATION_MODELS:
            self._attenuation_combo.addItem(model_name)
        self._attenuation_combo.currentTextChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Attenuation:", self._attenuation_combo)

        self._loop_check = QCheckBox("Loop playback continuously", self._group_box)
        self._loop_check.stateChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Looping:", self._loop_check)

        self._panning_check = QCheckBox("Enable stereo panning", self._group_box)
        self._panning_check.stateChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Panning:", self._panning_check)

    def _build_remove_row(self) -> None:
        """Create the Remove Audio Emitter action button."""
        self._remove_btn = QPushButton("Remove Audio Emitter", self._group_box)
        self._remove_btn.clicked.connect(self._on_remove_clicked)
        self._form.addRow("", self._remove_btn)

    def refresh(self) -> None:
        """Synchronize all audio emitter widgets in-place from DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        emitter = self._context.get_drawing_audio_emitter(drawing_id=self._drawing_id)
        if emitter is None:
            self._committed_snapshot = None
            return

        self._committed_snapshot = emitter.model_copy(deep=True)
        self._populate_controls(emitter=emitter)

    def _populate_controls(self, *, emitter: AudioEmitterModel) -> None:
        """Write emitter field values into form widgets with signals blocked."""
        widgets: tuple[QWidget, ...] = (
            self._id_edit,
            self._file_edit,
            self._bus_combo,
            self._volume_slider,
            self._volume_spin,
            self._min_distance_spin,
            self._max_distance_spin,
            self._attenuation_combo,
            self._loop_check,
            self._panning_check,
        )
        for widget in widgets:
            if shiboken6.isValid(widget):
                widget.blockSignals(True)
        try:
            self._id_edit.setText(emitter.id)
            self._file_edit.setText(emitter.file if emitter.file else "(None)")
            self._bus_combo.setCurrentText(emitter.bus.value)
            self._volume_spin.setValue(emitter.volume)
            self._volume_slider.setValue(round(emitter.volume * 100))
            self._min_distance_spin.setValue(emitter.min_distance)
            self._max_distance_spin.setValue(emitter.max_distance)
            self._attenuation_combo.setCurrentText(emitter.attenuation_model)
            self._loop_check.setChecked(emitter.loop)
            self._panning_check.setChecked(emitter.enable_panning)
        finally:
            for widget in widgets:
                if shiboken6.isValid(widget):
                    widget.blockSignals(False)

    def _build_emitter_from_controls(self, *, base: AudioEmitterModel) -> AudioEmitterModel:
        """Construct an updated AudioEmitterModel from the current widget values."""
        emitter_id = self._id_edit.text().strip() or base.id
        file_text = self._file_edit.text()
        file_val = "" if file_text == "(None)" else file_text
        min_dist = self._min_distance_spin.value()
        max_dist = max(1, max(self._max_distance_spin.value(), min_dist))
        att_text = self._attenuation_combo.currentText()
        attenuation = cast(
            Literal["linear", "smoothstep", "exponential"],
            att_text if att_text in _ATTENUATION_MODELS else "smoothstep",
        )
        return base.model_copy(
            update={
                "id": emitter_id,
                "file": file_val,
                "bus": AudioBus(self._bus_combo.currentText()),
                "volume": float(self._volume_spin.value()),
                "min_distance": min_dist,
                "max_distance": max_dist,
                "attenuation_model": attenuation,
                "loop": self._loop_check.isChecked(),
                "enable_panning": self._panning_check.isChecked(),
            }
        )

    def _on_volume_slider_changed(self, *, value: int) -> None:
        """Synchronize volume spinbox and preview emitter state when slider moves."""
        self._volume_spin.blockSignals(True)
        self._volume_spin.setValue(value / 100.0)
        self._volume_spin.blockSignals(False)
        self._preview_spinner_change()

    def _on_volume_spin_changed(self, *, value: float) -> None:
        """Synchronize volume slider and preview emitter state when spinbox changes."""
        self._volume_slider.blockSignals(True)
        self._volume_slider.setValue(round(value * 100))
        self._volume_slider.blockSignals(False)
        self._preview_spinner_change()

    def _preview_spinner_change(self) -> None:
        """Tier-1 live visual preview updating emitter radii/volume without pushing undo."""
        emitter = self._context.get_drawing_audio_emitter(drawing_id=self._drawing_id)
        if emitter is None or self._context.scene.audio is None:
            return
        updated = self._build_emitter_from_controls(base=emitter)
        for idx, existing in enumerate(self._context.scene.audio.emitters):
            if existing.target_entity_id == self._drawing_id:
                self._context.scene.audio.emitters[idx] = updated
                break
        self._is_previewing = True
        try:
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _commit_current_state(self) -> None:
        """Tier-2 commit pushing an atomic UpdateDrawingAudioCommand if values changed."""
        current = self._context.get_drawing_audio_emitter(drawing_id=self._drawing_id)
        if current is None:
            return
        old_emitter = self._committed_snapshot or current.model_copy(deep=True)
        new_emitter = self._build_emitter_from_controls(base=old_emitter)
        if new_emitter == old_emitter:
            return
        cmd = UpdateDrawingAudioCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            old_emitter=old_emitter,
            new_emitter=new_emitter,
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_browse_audio(self) -> None:
        """Open the scoped AudioPreviewPicker and commit the selected audio asset."""
        current_text = self._file_edit.text()
        current_asset = None if current_text in ("", "(None)") else current_text
        dlg = AudioPreviewPicker(
            context=self._context,
            scope_dir="assets/shared/audio/sfx",
            current_asset=current_asset,
            scene_bundle_dir=self._context.scene_bundle_dir,
            parent=self,
        )
        if dlg.exec() == AudioPreviewPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._file_edit.setText(selected)
                self._commit_current_state()

    def _on_clear_audio(self) -> None:
        """Clear the audio file path and commit the change via undo command."""
        self._file_edit.setText("(None)")
        self._commit_current_state()

    def _on_remove_clicked(self) -> None:
        """Invoke the parent remove callback to detach the audio emitter component."""
        if self._on_remove is not None:
            self._on_remove()
