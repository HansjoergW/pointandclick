"""Property inspector for editing static positional audio emitters in Scene Designer."""

from __future__ import annotations

from typing import Literal, cast

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.static_audio_commands import (
    DeleteStaticAudioEmitterCommand,
    UpdateStaticAudioEmitterCommand,
)
from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.audio_emitter_mutator import clamp_emitter_distances
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.pixel_geometry import PixelPoint

_ATTENUATION_MODELS: tuple[Literal["linear", "smoothstep", "exponential"], ...] = (
    "linear",
    "smoothstep",
    "exponential",
)


class StaticAudioEmitterInspector(QWidget):
    """Dedicated property inspector for a static positional AudioEmitterModel."""

    def __init__(
        self,
        *,
        emitter_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize StaticAudioEmitterInspector.

        Args:
            emitter_id: Identifier of the static audio emitter to edit.
            context: Active DocumentContext.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._emitter_id: str = emitter_id
        self._context: DocumentContext = context
        self._is_syncing: bool = False
        self._is_previewing: bool = False
        self._committed_snapshot: AudioEmitterModel | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(6)

        header = QLabel("Static Audio Emitter", self)
        header.setStyleSheet("font-weight: bold; font-size: 13px;")
        root.addWidget(header)

        self._form = QFormLayout()
        root.addLayout(self._form)

        self._build_identity_and_position_rows()
        self._build_audio_file_and_bus_rows()
        self._build_distance_and_playback_rows()
        self._build_remove_row(root=root)

        root.addStretch(1)
        self.refresh()

    def _build_identity_and_position_rows(self) -> None:
        """Construct emitter ID and integer position (x, y) spinbox rows."""
        self._id_edit = QLineEdit(self)
        self._id_edit.setObjectName("static_emitter_id_edit")
        self._id_edit.editingFinished.connect(self._on_id_editing_finished)
        self._form.addRow("Emitter ID:", self._id_edit)

        pos_row = QHBoxLayout()
        self._pos_x_spin = InspectorSpinBox(parent=self)
        self._pos_x_spin.setObjectName("static_emitter_pos_x_spin")
        self._pos_x_spin.setRange(-10000, 10000)
        self._pos_x_spin.setPrefix("X: ")
        self._pos_x_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._pos_x_spin.editingFinished.connect(self._commit_current_state)

        self._pos_y_spin = InspectorSpinBox(parent=self)
        self._pos_y_spin.setObjectName("static_emitter_pos_y_spin")
        self._pos_y_spin.setRange(-10000, 10000)
        self._pos_y_spin.setPrefix("Y: ")
        self._pos_y_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._pos_y_spin.editingFinished.connect(self._commit_current_state)

        pos_row.addWidget(self._pos_x_spin)
        pos_row.addWidget(self._pos_y_spin)
        self._form.addRow("Position:", pos_row)

    def _build_audio_file_and_bus_rows(self) -> None:
        """Construct audio file picker, bus selector, and volume controls."""
        file_row = QHBoxLayout()
        self._file_edit = QLineEdit(self)
        self._file_edit.setObjectName("static_emitter_file_edit")
        self._file_edit.setReadOnly(True)
        self._browse_btn = QPushButton("Browse...", self)
        self._browse_btn.clicked.connect(self._on_browse_audio)
        self._clear_btn = QPushButton("Clear", self)
        self._clear_btn.clicked.connect(self._on_clear_audio)
        file_row.addWidget(self._file_edit, 1)
        file_row.addWidget(self._browse_btn)
        file_row.addWidget(self._clear_btn)
        self._form.addRow("Audio File:", file_row)

        self._bus_combo = QComboBox(self)
        self._bus_combo.setObjectName("static_emitter_bus_combo")
        for bus in AudioBus:
            self._bus_combo.addItem(bus.value, bus)
        self._bus_combo.currentTextChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Bus:", self._bus_combo)

        vol_row = QHBoxLayout()
        self._volume_slider = QSlider(Qt.Orientation.Horizontal, self)
        self._volume_slider.setRange(0, 100)
        self._volume_slider.valueChanged.connect(lambda val: self._on_volume_slider_changed(value=val))
        self._volume_slider.sliderReleased.connect(self._commit_current_state)

        self._volume_spin = InspectorDoubleSpinBox(parent=self)
        self._volume_spin.setObjectName("static_emitter_volume_spin")
        self._volume_spin.setRange(0.0, 1.0)
        self._volume_spin.setSingleStep(0.05)
        self._volume_spin.setDecimals(2)
        self._volume_spin.valueChanged.connect(lambda val: self._on_volume_spin_changed(value=val))
        self._volume_spin.editingFinished.connect(self._commit_current_state)

        vol_row.addWidget(self._volume_slider, 1)
        vol_row.addWidget(self._volume_spin)
        self._form.addRow("Volume:", vol_row)

    def _build_distance_and_playback_rows(self) -> None:
        """Construct attenuation distance spinboxes, falloff curve, loop, and panning controls."""
        self._min_dist_spin = InspectorSpinBox(parent=self)
        self._min_dist_spin.setObjectName("static_emitter_min_dist_spin")
        self._min_dist_spin.setRange(0, 10000)
        self._min_dist_spin.setSuffix(" px")
        self._min_dist_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._min_dist_spin.editingFinished.connect(self._commit_current_state)
        self._form.addRow("Min Distance:", self._min_dist_spin)

        self._max_dist_spin = InspectorSpinBox(parent=self)
        self._max_dist_spin.setObjectName("static_emitter_max_dist_spin")
        self._max_dist_spin.setRange(1, 10000)
        self._max_dist_spin.setSuffix(" px")
        self._max_dist_spin.valueChanged.connect(lambda _: self._preview_spinner_change())
        self._max_dist_spin.editingFinished.connect(self._commit_current_state)
        self._form.addRow("Max Distance:", self._max_dist_spin)

        self._attenuation_combo = QComboBox(self)
        self._attenuation_combo.setObjectName("static_emitter_attenuation_combo")
        for model_name in _ATTENUATION_MODELS:
            self._attenuation_combo.addItem(model_name)
        self._attenuation_combo.currentTextChanged.connect(lambda _: self._commit_current_state())
        self._form.addRow("Attenuation:", self._attenuation_combo)

        self._loop_check = QCheckBox("Loop continuously", self)
        self._loop_check.setObjectName("static_emitter_loop_check")
        self._loop_check.toggled.connect(lambda _: self._commit_current_state())
        self._form.addRow("", self._loop_check)

        self._panning_check = QCheckBox("Enable stereo panning", self)
        self._panning_check.setObjectName("static_emitter_panning_check")
        self._panning_check.toggled.connect(lambda _: self._commit_current_state())
        self._form.addRow("", self._panning_check)

    def _build_remove_row(self, *, root: QVBoxLayout) -> None:
        """Construct the emitter deletion action button."""
        self._remove_btn = QPushButton("Remove Audio Emitter", self)
        self._remove_btn.setObjectName("static_emitter_remove_btn")
        self._remove_btn.clicked.connect(self._on_remove_clicked)
        root.addWidget(self._remove_btn)

    def refresh(self) -> None:
        """Synchronize all controls in-place from DocumentContext without emitting signals."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        emitter = self._context.get_static_audio_emitter(emitter_id=self._emitter_id)
        if emitter is None:
            self.setEnabled(False)
            return
        self.setEnabled(True)
        self._committed_snapshot = emitter.model_copy(deep=True)
        self._populate_controls(emitter=emitter)

    def _populate_controls(self, *, emitter: AudioEmitterModel) -> None:
        """Populate widget values with signals blocked to avoid feedback loops."""
        self._is_syncing = True
        widgets = (
            self._id_edit,
            self._pos_x_spin,
            self._pos_y_spin,
            self._file_edit,
            self._bus_combo,
            self._volume_slider,
            self._volume_spin,
            self._min_dist_spin,
            self._max_dist_spin,
            self._attenuation_combo,
            self._loop_check,
            self._panning_check,
        )
        for widget in widgets:
            widget.blockSignals(True)
        try:
            self._id_edit.setText(emitter.id)
            pos = emitter.position or PixelPoint(x=0, y=0)
            self._pos_x_spin.setValue(pos.x)
            self._pos_y_spin.setValue(pos.y)
            self._file_edit.setText(emitter.file)
            bus_idx = self._bus_combo.findText(emitter.bus.value)
            if bus_idx >= 0:
                self._bus_combo.setCurrentIndex(bus_idx)
            self._volume_slider.setValue(round(emitter.volume * 100))
            self._volume_spin.setValue(emitter.volume)
            self._min_dist_spin.setValue(emitter.min_distance)
            self._max_dist_spin.setValue(emitter.max_distance)
            att_idx = self._attenuation_combo.findText(emitter.attenuation_model)
            if att_idx >= 0:
                self._attenuation_combo.setCurrentIndex(att_idx)
            self._loop_check.setChecked(emitter.loop)
            self._panning_check.setChecked(emitter.enable_panning)
        finally:
            for widget in widgets:
                widget.blockSignals(False)
            self._is_syncing = False

    def _build_emitter_from_controls(self, *, base: AudioEmitterModel) -> AudioEmitterModel:
        """Build a validated AudioEmitterModel snapshot from current widget state."""
        min_dist, max_dist = clamp_emitter_distances(
            min_distance=self._min_dist_spin.value(),
            max_distance=self._max_dist_spin.value(),
        )
        att_text = self._attenuation_combo.currentText()
        attenuation: Literal["linear", "smoothstep", "exponential"] = (
            cast(Literal["linear", "smoothstep", "exponential"], att_text)
            if att_text in _ATTENUATION_MODELS
            else base.attenuation_model
        )
        bus_text = self._bus_combo.currentText()
        bus = AudioBus(bus_text) if bus_text in {b.value for b in AudioBus} else base.bus
        candidate_id = self._id_edit.text().strip()
        resolved_id = (
            candidate_id
            if self._context.is_audio_emitter_id_unique(candidate_id=candidate_id, exclude_id=base.id)
            else base.id
        )
        return base.model_copy(
            update={
                "id": resolved_id,
                "file": self._file_edit.text().strip(),
                "bus": bus,
                "position": PixelPoint(x=self._pos_x_spin.value(), y=self._pos_y_spin.value()),
                "target_entity_id": None,
                "min_distance": min_dist,
                "max_distance": max_dist,
                "volume": round(self._volume_spin.value(), 2),
                "loop": self._loop_check.isChecked(),
                "enable_panning": self._panning_check.isChecked(),
                "attenuation_model": attenuation,
            }
        )

    def _on_id_editing_finished(self) -> None:
        """Validate proposed emitter ID; revert on empty/duplicate or commit rename."""
        if self._is_syncing:
            return
        candidate = self._id_edit.text().strip()
        if not self._context.is_audio_emitter_id_unique(candidate_id=candidate, exclude_id=self._emitter_id):
            self._id_edit.blockSignals(True)
            self._id_edit.setText(self._emitter_id)
            self._id_edit.blockSignals(False)
            return
        self._commit_current_state()

    def _on_volume_slider_changed(self, *, value: int) -> None:
        """Sync volume spinbox with slider and preview live."""
        if self._is_syncing:
            return
        self._volume_spin.blockSignals(True)
        self._volume_spin.setValue(value / 100.0)
        self._volume_spin.blockSignals(False)
        self._preview_spinner_change()

    def _on_volume_spin_changed(self, *, value: float) -> None:
        """Sync volume slider with spinbox and preview live."""
        if self._is_syncing:
            return
        self._volume_slider.blockSignals(True)
        self._volume_slider.setValue(round(value * 100))
        self._volume_slider.blockSignals(False)
        self._preview_spinner_change()

    def _preview_spinner_change(self) -> None:
        """Tier-1 live visual preview updating position/radii/volume without pushing undo."""
        if self._is_syncing:
            return
        emitter = self._context.get_static_audio_emitter(emitter_id=self._emitter_id)
        if emitter is None or self._context.scene.audio is None:
            return
        updated = self._build_emitter_from_controls(base=emitter).model_copy(update={"id": emitter.id})
        for idx, existing in enumerate(self._context.scene.audio.emitters):
            if existing.target_entity_id is None and existing.id == self._emitter_id:
                self._context.scene.audio.emitters[idx] = updated
                break
        self._is_previewing = True
        try:
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _commit_current_state(self) -> None:
        """Tier-2 commit pushing an atomic UpdateStaticAudioEmitterCommand if values changed."""
        if self._is_syncing:
            return
        current = self._context.get_static_audio_emitter(emitter_id=self._emitter_id)
        if current is None:
            return
        old_emitter = self._committed_snapshot or current.model_copy(deep=True)
        new_emitter = self._build_emitter_from_controls(base=old_emitter)
        if new_emitter == old_emitter:
            self._populate_controls(emitter=old_emitter)
            return
        renamed = new_emitter.id != old_emitter.id
        cmd = UpdateStaticAudioEmitterCommand(
            context=self._context,
            old_emitter=old_emitter,
            new_emitter=new_emitter,
        )
        self._emitter_id = new_emitter.id
        self._committed_snapshot = new_emitter.model_copy(deep=True)
        self._context.push_command(command=cmd)
        if not renamed:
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
        """Clear the audio asset path and commit."""
        self._file_edit.setText("")
        self._commit_current_state()

    def _on_remove_clicked(self) -> None:
        """Delete this static audio emitter via an atomic QUndoCommand."""
        cmd = DeleteStaticAudioEmitterCommand(context=self._context, emitter_id=self._emitter_id)
        self._context.push_command(command=cmd)
