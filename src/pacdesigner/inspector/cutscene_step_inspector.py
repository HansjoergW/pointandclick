"""Contextual property inspector for editing individual cutscene steps in pacdesigner."""

from typing import Literal, cast

import shiboken6
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.cutscene_commands import UpdateCutsceneStepsCommand
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.cutscene_mutator import CutsceneMutator, StepPath
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.json.loader import load_data_file
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepPlayAnimation,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.animation.models import SpriteManifestModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

_DEFAULT_ANIMATION_KEYS: tuple[str, ...] = ("idle", "wait", "walk", "loop")


class CutsceneStepInspector(QWidget):
    """Schema-driven contextual form for editing a selected cutscene step."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        cutscene_id: str,
        step_path: StepPath,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize CutsceneStepInspector for a specific step path.

        Args:
            context: Active DocumentContext.
            cutscene_id: Cutscene identifier containing the step.
            step_path: Nested tuple index path to the step.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._cutscene_id: str = cutscene_id
        self._step_path: StepPath = step_path
        self._is_previewing: bool = False
        self._preview_steps_origin: list[CutsceneStepModel] | None = None

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        step = self._get_current_step()
        action_title = step.action if step is not None else "unknown"
        self._header = QLabel(f"<h3>Step: {action_title}</h3>", self)
        self._form.addRow(self._header)

        self._entity_combo: QComboBox | None = None
        self._target_mode_combo: QComboBox | None = None
        self._target_entity_combo: QComboBox | None = None
        self._pos_x_spin: QSpinBox | None = None
        self._pos_y_spin: QSpinBox | None = None
        self._store_origin_check: QCheckBox | None = None
        self._direction_combo: QComboBox | None = None
        self._animation_combo: QComboBox | None = None
        self._loop_check: QCheckBox | None = None
        self._wait_check: QCheckBox | None = None
        self._duration_spin: QDoubleSpinBox | None = None
        self._zoom_spin: QDoubleSpinBox | None = None
        self._dialog_edit: QLineEdit | None = None
        self._speaker_edit: QLineEdit | None = None
        self._pos_row_label: QLabel | None = None
        self._target_entity_label: QLabel | None = None

        self._build_section_for_step(step=step)
        self._layout.addStretch()
        self.refresh()

    def _get_current_step(self) -> CutsceneStepModel | None:
        """Resolve the current CutsceneStepModel from DocumentContext safely."""
        steps = self._context.scene.cutscenes.get(self._cutscene_id)
        if not steps:
            return None
        try:
            return CutsceneMutator.get_step(steps=steps, path=self._step_path)
        except (IndexError, ValueError):
            return None

    def _build_section_for_step(self, *, step: CutsceneStepModel | None) -> None:
        """Dispatch section construction based on the concrete step type."""
        if step is None:
            self._form.addRow(QLabel("Step no longer exists.", self))
            return
        if isinstance(
            step,
            (
                CutsceneStepWalkTo,
                CutsceneStepFaceEntity,
                CutsceneStepReturnToOrigin,
                CutsceneStepPauseEntity,
                CutsceneStepResumeEntity,
            ),
        ):
            self._build_movement_section(step=step)
        elif isinstance(step, CutsceneStepPlayAnimation):
            self._build_animation_section()
        elif isinstance(step, (CutsceneStepCameraZoom, CutsceneStepCameraReset)):
            self._build_camera_section(step=step)
        elif isinstance(step, CutsceneStepStartDialog):
            self._build_dialog_section()
        elif isinstance(step, CutsceneStepWait):
            self._build_timing_section()
        elif isinstance(step, (CutsceneStepParallel, CutsceneStepSequential)):
            self._form.addRow(QLabel(f"Composite block ({len(step.steps)} child steps).", self))

    def _build_movement_section(self, *, step: CutsceneStepModel) -> None:
        """Build entity choreography parameter fields (walk_to, face_entity, pause/resume/return)."""
        self._entity_combo = QComboBox(self)
        self._entity_combo.currentTextChanged.connect(lambda _: self._commit_changes())
        self._form.addRow("Entity:", self._entity_combo)

        if isinstance(step, CutsceneStepFaceEntity):
            self._direction_combo = QComboBox(self)
            self._direction_combo.addItems(["left", "right", "up", "down"])
            self._direction_combo.currentTextChanged.connect(lambda _: self._commit_changes())
            self._form.addRow("Direction:", self._direction_combo)
            return

        if isinstance(step, CutsceneStepWalkTo):
            self._target_mode_combo = QComboBox(self)
            self._target_mode_combo.addItems(["absolute", "relative_entity"])
            self._target_mode_combo.currentTextChanged.connect(lambda _: self._commit_changes())
            self._form.addRow("Target Mode:", self._target_mode_combo)

            self._target_entity_combo = QComboBox(self)
            self._target_entity_combo.currentTextChanged.connect(lambda _: self._commit_changes())
            self._target_entity_label = QLabel("Target Entity:", self)
            self._form.addRow(self._target_entity_label, self._target_entity_combo)

            self._pos_x_spin = InspectorSpinBox(parent=self)
            self._pos_x_spin.setRange(-10000, 10000)
            self._pos_x_spin.valueChanged.connect(lambda _v: self._on_step_preview())
            self._pos_x_spin.editingFinished.connect(self._commit_changes)
            self._pos_y_spin = InspectorSpinBox(parent=self)
            self._pos_y_spin.setRange(-10000, 10000)
            self._pos_y_spin.valueChanged.connect(lambda _v: self._on_step_preview())
            self._pos_y_spin.editingFinished.connect(self._commit_changes)
            self._pos_row_label = QLabel("Position X:", self)
            self._form.addRow(self._pos_row_label, self._pos_x_spin)
            self._form.addRow("Position / Offset Y:", self._pos_y_spin)

            self._store_origin_check = QCheckBox("Store Pre-Cutscene Origin", self)
            self._store_origin_check.toggled.connect(lambda _: self._commit_changes())
            self._form.addRow(self._store_origin_check)

            self._pick_target_btn = QPushButton("Pick on Canvas", self)
            self._pick_target_btn.clicked.connect(
                lambda: self._context.request_walk_target_pick(
                    cutscene_id=self._cutscene_id,
                    step_path=self._step_path,
                )
            )
            self._form.addRow(self._pick_target_btn)

    def _build_animation_section(self) -> None:
        """Build play_animation entity, dynamic manifest animation selector, loop, and wait controls."""
        self._entity_combo = QComboBox(self)
        self._entity_combo.currentTextChanged.connect(lambda _: self._on_animation_entity_changed())
        self._form.addRow("Entity:", self._entity_combo)

        self._animation_combo = QComboBox(self)
        self._animation_combo.setEditable(True)
        self._animation_combo.currentTextChanged.connect(lambda _: self._commit_changes())
        self._form.addRow("Animation:", self._animation_combo)

        self._loop_check = QCheckBox("Loop", self)
        self._loop_check.toggled.connect(lambda checked: self._on_loop_toggled(checked=checked))
        self._form.addRow(self._loop_check)

        self._wait_check = QCheckBox("Wait for Completion", self)
        self._wait_check.toggled.connect(lambda _: self._commit_changes())
        self._form.addRow(self._wait_check)

    def _build_camera_section(self, *, step: CutsceneStepCameraZoom | CutsceneStepCameraReset) -> None:
        """Build camera_zoom and camera_reset parameter controls."""
        if isinstance(step, CutsceneStepCameraZoom):
            self._zoom_spin = InspectorDoubleSpinBox(parent=self)
            self._zoom_spin.setRange(0.1, 10.0)
            self._zoom_spin.setSingleStep(0.1)
            self._zoom_spin.valueChanged.connect(lambda _v: self._on_step_preview())
            self._zoom_spin.editingFinished.connect(self._commit_changes)
            self._form.addRow("Zoom Factor:", self._zoom_spin)

            self._target_entity_combo = QComboBox(self)
            self._target_entity_combo.currentIndexChanged.connect(lambda _: self._commit_changes())
            self._form.addRow("Target Entity:", self._target_entity_combo)

        self._duration_spin = InspectorDoubleSpinBox(parent=self)
        self._duration_spin.setRange(0.0, 60.0)
        self._duration_spin.setSingleStep(0.1)
        self._duration_spin.editingFinished.connect(self._commit_changes)
        self._form.addRow("Duration (s):", self._duration_spin)

        self._wait_check = QCheckBox("Wait for Completion", self)
        self._wait_check.toggled.connect(lambda _: self._commit_changes())
        self._form.addRow(self._wait_check)

    def _build_dialog_section(self) -> None:
        """Build start_dialog payload (ink:<knot> or literal/i18n) and speaker controls."""
        self._dialog_edit = QLineEdit(self)
        self._dialog_edit.setPlaceholderText("ink:knot_name or literal/i18n text")
        self._dialog_edit.editingFinished.connect(self._commit_changes)
        self._form.addRow("Dialog:", self._dialog_edit)

        self._speaker_edit = QLineEdit(self)
        self._speaker_edit.setPlaceholderText("Optional speaker ID")
        self._speaker_edit.editingFinished.connect(self._commit_changes)
        self._form.addRow("Speaker:", self._speaker_edit)

    def _build_timing_section(self) -> None:
        """Build wait duration control."""
        self._duration_spin = InspectorDoubleSpinBox(parent=self)
        self._duration_spin.setRange(0.0, 600.0)
        self._duration_spin.setSingleStep(0.25)
        self._duration_spin.editingFinished.connect(self._commit_changes)
        self._form.addRow("Duration (s):", self._duration_spin)

    def available_entities(self) -> list[str]:
        """Return canonical scene entity identifiers (player + named drawings)."""
        ids = ["player"]
        for drawing in self._context.scene.scenery.drawings or []:
            if drawing.id and drawing.id not in ids:
                ids.append(drawing.id)
        return ids

    def resolve_entity_animations(self, *, entity_id: str) -> list[str]:
        """Resolve animation keys from the entity's Sprite-Sheet Manifest if available.

        Args:
            entity_id: Target entity identifier.

        Returns:
            Sorted list of animation sequence keys from the manifest or default fallbacks.
        """
        drawing = self._context.get_drawing(drawing_id=entity_id)
        if not isinstance(drawing, AnimatedSpriteDrawingModel) or not drawing.image:
            return list(_DEFAULT_ANIMATION_KEYS)
        resolved = self._context.resolve_asset_path(relative_path=drawing.image)
        if resolved is None or not resolved.exists():
            alt = self._context.resolve_asset_path(relative_path=f"assets/{drawing.image}")
            if alt is not None and alt.exists():
                resolved = alt
        if resolved is None:
            return list(_DEFAULT_ANIMATION_KEYS)
        candidates = (
            [resolved]
            if resolved.suffix.lower() in {".yaml", ".yml", ".json"}
            else [resolved.with_suffix(".yaml"), resolved.with_suffix(".json")]
        )
        for candidate in candidates:
            if not candidate.exists():
                continue
            try:
                raw = load_data_file(path=candidate)
                manifest = SpriteManifestModel.model_validate(raw)
                keys = sorted(manifest.animations.keys())
                if keys:
                    return keys
            except Exception:
                continue
        return list(_DEFAULT_ANIMATION_KEYS)

    def _populate_entity_combo(self, *, combo: QComboBox, selected: str | None, include_none: bool = False) -> None:
        """Populate an entity selector combo box with signal blocking."""
        combo.blockSignals(True)
        combo.clear()
        if include_none:
            combo.addItem("(None)", None)
        for eid in self.available_entities():
            combo.addItem(eid, eid)
        if selected is not None and combo.findData(selected) < 0:
            combo.addItem(selected, selected)
        idx = combo.findData(selected)
        combo.setCurrentIndex(idx if idx >= 0 else 0)
        combo.blockSignals(False)

    def refresh(self) -> None:
        """Reload all step parameter widgets in-place from DocumentContext."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        step = self._get_current_step()
        if step is None:
            return
        if isinstance(step, CutsceneStepWalkTo):
            self._refresh_walk_to(step=step)
        elif isinstance(step, CutsceneStepFaceEntity):
            self._refresh_face(step=step)
        elif isinstance(step, (CutsceneStepReturnToOrigin, CutsceneStepPauseEntity, CutsceneStepResumeEntity)):
            if self._entity_combo is not None:
                self._populate_entity_combo(combo=self._entity_combo, selected=step.entity_id)
        elif isinstance(step, CutsceneStepPlayAnimation):
            self._refresh_play_animation(step=step)
        elif isinstance(step, CutsceneStepCameraZoom):
            self._refresh_camera_zoom(step=step)
        elif isinstance(step, CutsceneStepCameraReset):
            self._refresh_camera_reset(step=step)
        elif isinstance(step, CutsceneStepStartDialog):
            self._refresh_dialog(step=step)
        elif isinstance(step, CutsceneStepWait) and self._duration_spin is not None:
            self._duration_spin.blockSignals(True)
            self._duration_spin.setValue(step.duration)
            self._duration_spin.blockSignals(False)

    def _refresh_walk_to(self, *, step: CutsceneStepWalkTo) -> None:
        """Populate walk_to controls and toggle absolute/relative field visibility."""
        if self._entity_combo is not None:
            self._populate_entity_combo(combo=self._entity_combo, selected=step.entity_id)
        if self._target_mode_combo is not None:
            self._target_mode_combo.blockSignals(True)
            self._target_mode_combo.setCurrentText(step.target)
            self._target_mode_combo.blockSignals(False)
        is_rel = step.target == "relative_entity"
        if self._target_entity_combo is not None and self._target_entity_label is not None:
            self._populate_entity_combo(combo=self._target_entity_combo, selected=step.target_entity_id)
            self._target_entity_combo.setVisible(is_rel)
            self._target_entity_label.setVisible(is_rel)
        if self._pos_row_label is not None:
            self._pos_row_label.setText("Offset X:" if is_rel else "Position X:")
        pt = (step.offset if is_rel else step.position) or PixelPoint(x=0, y=0)
        if self._pos_x_spin is not None and self._pos_y_spin is not None:
            self._pos_x_spin.blockSignals(True)
            self._pos_y_spin.blockSignals(True)
            self._pos_x_spin.setValue(pt.x)
            self._pos_y_spin.setValue(pt.y)
            self._pos_x_spin.blockSignals(False)
            self._pos_y_spin.blockSignals(False)
        if self._store_origin_check is not None:
            self._store_origin_check.blockSignals(True)
            self._store_origin_check.setChecked(step.is_origin_stored)
            self._store_origin_check.blockSignals(False)

    def _refresh_face(self, *, step: CutsceneStepFaceEntity) -> None:
        """Populate face_entity controls."""
        if self._entity_combo is not None:
            self._populate_entity_combo(combo=self._entity_combo, selected=step.entity_id)
        if self._direction_combo is not None:
            self._direction_combo.blockSignals(True)
            self._direction_combo.setCurrentText(step.direction)
            self._direction_combo.blockSignals(False)

    def _refresh_play_animation(self, *, step: CutsceneStepPlayAnimation) -> None:
        """Populate play_animation controls with entity manifest animation keys."""
        if self._entity_combo is not None:
            self._populate_entity_combo(combo=self._entity_combo, selected=step.entity_id)
        if self._animation_combo is not None:
            self._animation_combo.blockSignals(True)
            self._animation_combo.clear()
            keys = self.resolve_entity_animations(entity_id=step.entity_id)
            for k in keys:
                self._animation_combo.addItem(k)
            if self._animation_combo.findText(step.animation) < 0:
                self._animation_combo.addItem(step.animation)
            self._animation_combo.setCurrentText(step.animation)
            self._animation_combo.blockSignals(False)
        if self._loop_check is not None and self._wait_check is not None:
            self._loop_check.blockSignals(True)
            self._wait_check.blockSignals(True)
            self._loop_check.setChecked(step.loop)
            self._wait_check.setChecked(step.should_wait)
            self._wait_check.setEnabled(not step.loop)
            self._loop_check.blockSignals(False)
            self._wait_check.blockSignals(False)

    def _refresh_camera_zoom(self, *, step: CutsceneStepCameraZoom) -> None:
        """Populate camera_zoom controls."""
        if self._zoom_spin is not None:
            self._zoom_spin.blockSignals(True)
            self._zoom_spin.setValue(step.zoom)
            self._zoom_spin.blockSignals(False)
        if self._target_entity_combo is not None:
            self._populate_entity_combo(
                combo=self._target_entity_combo,
                selected=step.target_entity_id,
                include_none=True,
            )
        if self._duration_spin is not None:
            self._duration_spin.blockSignals(True)
            self._duration_spin.setValue(step.duration)
            self._duration_spin.blockSignals(False)
        if self._wait_check is not None:
            self._wait_check.blockSignals(True)
            self._wait_check.setChecked(step.should_wait)
            self._wait_check.blockSignals(False)

    def _refresh_camera_reset(self, *, step: CutsceneStepCameraReset) -> None:
        """Populate camera_reset controls."""
        if self._duration_spin is not None:
            self._duration_spin.blockSignals(True)
            self._duration_spin.setValue(step.duration)
            self._duration_spin.blockSignals(False)
        if self._wait_check is not None:
            self._wait_check.blockSignals(True)
            self._wait_check.setChecked(step.should_wait)
            self._wait_check.blockSignals(False)

    def _refresh_dialog(self, *, step: CutsceneStepStartDialog) -> None:
        """Populate start_dialog controls."""
        if self._dialog_edit is not None:
            self._dialog_edit.blockSignals(True)
            self._dialog_edit.setText(step.dialog)
            self._dialog_edit.blockSignals(False)
        if self._speaker_edit is not None:
            self._speaker_edit.blockSignals(True)
            self._speaker_edit.setText(step.speaker or "")
            self._speaker_edit.blockSignals(False)

    def _on_animation_entity_changed(self) -> None:
        """Refresh animation key list when target entity changes and commit."""
        self._commit_changes()
        self.refresh()

    def _on_loop_toggled(self, *, checked: bool) -> None:
        """Disable and uncheck wait when loop=True to preserve model validity."""
        if self._wait_check is not None:
            self._wait_check.blockSignals(True)
            if checked:
                self._wait_check.setChecked(False)
            self._wait_check.setEnabled(not checked)
            self._wait_check.blockSignals(False)
        self._commit_changes()

    def _build_updated_step(self, *, current: CutsceneStepModel) -> CutsceneStepModel:
        """Construct the updated CutsceneStepModel from current widget values."""
        if isinstance(current, CutsceneStepWalkTo):
            mode = cast(
                Literal["absolute", "relative_entity"],
                self._target_mode_combo.currentText() if self._target_mode_combo else current.target,
            )
            pt = PixelPoint(
                x=self._pos_x_spin.value() if self._pos_x_spin else 0,
                y=self._pos_y_spin.value() if self._pos_y_spin else 0,
            )
            return CutsceneStepWalkTo(
                action="walk_to",
                entity_id=self._entity_combo.currentText() if self._entity_combo else current.entity_id,
                target=mode,
                position=pt if mode == "absolute" else None,
                target_entity_id=(
                    self._target_entity_combo.currentText()
                    if mode == "relative_entity" and self._target_entity_combo
                    else None
                ),
                offset=pt if mode == "relative_entity" else PixelPoint(x=0, y=0),
                store_origin=self._store_origin_check.isChecked() if self._store_origin_check else False,
            )
        if isinstance(current, CutsceneStepFaceEntity):
            direction = cast(
                Literal["left", "right", "up", "down"],
                self._direction_combo.currentText() if self._direction_combo else current.direction,
            )
            return CutsceneStepFaceEntity(
                action="face_entity",
                entity_id=self._entity_combo.currentText() if self._entity_combo else current.entity_id,
                direction=direction,
            )
        if isinstance(current, CutsceneStepPlayAnimation):
            loop = self._loop_check.isChecked() if self._loop_check else False
            wait = False if loop else (self._wait_check.isChecked() if self._wait_check else True)
            return CutsceneStepPlayAnimation(
                action="play_animation",
                entity_id=self._entity_combo.currentText() if self._entity_combo else current.entity_id,
                animation=self._animation_combo.currentText() if self._animation_combo else current.animation,
                loop=loop,
                wait=wait,
            )
        if isinstance(current, CutsceneStepCameraZoom):
            target_data = self._target_entity_combo.currentData() if self._target_entity_combo else None
            return CutsceneStepCameraZoom(
                action="camera_zoom",
                zoom=self._zoom_spin.value() if self._zoom_spin else current.zoom,
                duration=self._duration_spin.value() if self._duration_spin else current.duration,
                target_entity_id=str(target_data) if target_data is not None else None,
                wait=self._wait_check.isChecked() if self._wait_check else current.should_wait,
            )
        if isinstance(current, CutsceneStepCameraReset):
            return CutsceneStepCameraReset(
                action="camera_reset",
                duration=self._duration_spin.value() if self._duration_spin else current.duration,
                wait=self._wait_check.isChecked() if self._wait_check else current.should_wait,
            )
        if isinstance(current, CutsceneStepStartDialog):
            speaker_raw = self._speaker_edit.text().strip() if self._speaker_edit else ""
            return CutsceneStepStartDialog(
                action="start_dialog",
                dialog=self._dialog_edit.text() if self._dialog_edit else current.dialog,
                speaker=speaker_raw or None,
            )
        if isinstance(current, CutsceneStepWait):
            return CutsceneStepWait(
                action="wait",
                duration=self._duration_spin.value() if self._duration_spin else current.duration,
            )
        if isinstance(current, (CutsceneStepReturnToOrigin, CutsceneStepPauseEntity, CutsceneStepResumeEntity)):
            eid = self._entity_combo.currentText() if self._entity_combo else current.entity_id
            return current.model_copy(update={"entity_id": eid})
        return current

    def _on_step_preview(self) -> None:
        """Live-preview step position or zoom edits on canvas without pushing an undo command."""
        current = self._get_current_step()
        if current is None:
            return
        if self._preview_steps_origin is None:
            self._preview_steps_origin = CutsceneMutator.clone_steps(
                steps=self._context.scene.cutscenes.get(self._cutscene_id, [])
            )
        new_step = self._build_updated_step(current=current)
        self._is_previewing = True
        try:
            self._context.scene.cutscenes[self._cutscene_id] = CutsceneMutator.update_step(
                steps=self._context.scene.cutscenes[self._cutscene_id],
                path=self._step_path,
                new_step=new_step,
            )
            self._context.cutscene_changed.emit(self._cutscene_id)
        finally:
            self._is_previewing = False

    def _commit_changes(self) -> None:
        """Push an atomic UpdateCutsceneStepsCommand when step parameters change."""
        if self._preview_steps_origin is not None:
            self._context.scene.cutscenes[self._cutscene_id] = self._preview_steps_origin
            self._preview_steps_origin = None
        current = self._get_current_step()
        if current is None:
            return
        new_step = self._build_updated_step(current=current)
        if new_step == current:
            return
        updated = CutsceneMutator.update_step(
            steps=self._context.scene.cutscenes[self._cutscene_id],
            path=self._step_path,
            new_step=new_step,
        )
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=self._cutscene_id,
            new_steps=updated,
            text=f"Update Cutscene Step '{current.action}'",
        )
        self._context.push_command(command=cmd)
        self.refresh()
