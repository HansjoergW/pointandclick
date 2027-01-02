"""PlayerInspector configuring player start position, state, and perspective scaling."""

import shiboken6
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.cutscene_commands import UpdateInitialCutsceneCommand
from pacdesigner.commands.scene_property_commands import UpdatePlayerPropertyCommand
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.inspector.sprite_visual_override_widgets import (
    OverrideCheckBoxRow,
    OverrideSpinBoxRow,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.animation.models import (
    SpriteDefaultsModel,
    load_sprite_manifest_defaults,
)

_MODE_INHERIT = "inherit"
_MODE_CUSTOM = "custom"
_MODE_DISABLED = "disabled"


class PlayerInspector(QWidget):
    """Property editor for player spawn coordinates, action, and perspective scaling."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize PlayerInspector.

        Args:
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._has_start_preview_origin: bool = False
        self._preview_start_origin: PixelPoint | None = None
        self._has_ps_preview_baseline: bool = False
        self._ps_preview_baseline: PerspectiveScalingModel | None = None

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        header = QLabel("<h3>Player Configuration</h3>", self)
        self._form.addRow(header)

        pos_layout = QHBoxLayout()
        self._x_spin = InspectorSpinBox(parent=self)
        self._x_spin.setRange(-10000, 10000)
        self._x_spin.setPrefix("X: ")
        self._x_spin.valueChanged.connect(lambda _v: self._on_start_point_preview())
        self._x_spin.editingFinished.connect(self._on_values_committed)

        self._y_spin = InspectorSpinBox(parent=self)
        self._y_spin.setRange(-10000, 10000)
        self._y_spin.setPrefix("Y: ")
        self._y_spin.valueChanged.connect(lambda _v: self._on_start_point_preview())
        self._y_spin.editingFinished.connect(self._on_values_committed)

        pos_layout.addWidget(self._x_spin)
        pos_layout.addWidget(self._y_spin)
        self._form.addRow("Start Position:", pos_layout)

        self._action_combo = QComboBox(self)
        self._action_combo.addItems(["wait", "idle", "walk", "custom"])
        self._action_combo.currentTextChanged.connect(self._on_values_committed)
        self._form.addRow("Initial Action:", self._action_combo)

        self._initial_cutscene_combo = QComboBox(self)
        self._initial_cutscene_combo.currentIndexChanged.connect(self._on_initial_cutscene_changed)
        self._form.addRow("Initial Cutscene:", self._initial_cutscene_combo)

        self._draw_shadow_row = OverrideCheckBoxRow(label="Render drop shadow", parent=self)
        self._draw_shadow_chk = self._draw_shadow_row.checkbox
        self._draw_shadow_row.override_toggled.connect(lambda checked: self._on_draw_shadow_toggled(checked=checked))
        self._draw_shadow_row.reset_requested.connect(self._on_draw_shadow_reset)
        self._form.addRow("", self._draw_shadow_row)

        self._build_vertical_offset_controls()
        self._build_scaling_section()
        self._layout.addStretch()

        self.refresh()

    def _build_vertical_offset_controls(self) -> None:
        """Construct two-tier Anchor Offset Y and Elevation override rows."""
        self._anchor_offset_y_row = OverrideSpinBoxRow(
            minimum=-9999,
            maximum=9999,
            step=1,
            tooltip="Vertical pixels from bottom of player sprite frame to feet ground-contact line",
            parent=self,
        )
        self._anchor_offset_y_spin = self._anchor_offset_y_row.spinbox
        self._anchor_offset_y_row.preview_changed.connect(lambda val: self._on_anchor_offset_y_preview(value=val))
        self._anchor_offset_y_row.override_committed.connect(
            lambda val, old_val: self._on_anchor_offset_y_committed(value=val, old_value=old_val)
        )
        self._anchor_offset_y_row.reset_requested.connect(self._on_anchor_offset_y_reset)
        self._form.addRow("Anchor Offset Y:", self._anchor_offset_y_row)

        self._elevation_row = OverrideSpinBoxRow(
            minimum=-9999,
            maximum=9999,
            step=1,
            tooltip="Hover height in virtual pixels above the ground plane",
            parent=self,
        )
        self._elevation_spin = self._elevation_row.spinbox
        self._elevation_row.preview_changed.connect(lambda val: self._on_elevation_preview(value=val))
        self._elevation_row.override_committed.connect(
            lambda val, old_val: self._on_elevation_committed(value=val, old_value=old_val)
        )
        self._elevation_row.reset_requested.connect(self._on_elevation_reset)
        self._form.addRow("Elevation:", self._elevation_row)

    def _build_scaling_section(self) -> None:
        """Construct the 3-mode perspective scaling QGroupBox."""
        self._scaling_box = QGroupBox("Perspective Scaling", self)
        scale_form = QFormLayout(self._scaling_box)

        self._perspective_mode_combo = QComboBox(self._scaling_box)
        self._perspective_mode_combo.addItem("Inherit (Scene Default)", _MODE_INHERIT)
        self._perspective_mode_combo.addItem("Custom Override", _MODE_CUSTOM)
        self._perspective_mode_combo.addItem("Disabled", _MODE_DISABLED)
        self._perspective_mode_combo.currentIndexChanged.connect(self._on_perspective_mode_changed)
        scale_form.addRow("Mode:", self._perspective_mode_combo)

        self._perspective_info_label = QLabel("", self._scaling_box)
        self._perspective_info_label.setWordWrap(True)
        self._perspective_info_label.setStyleSheet("color: #6b7280; font-style: italic;")
        scale_form.addRow(self._perspective_info_label)

        self._y_near_spin = InspectorSpinBox(parent=self._scaling_box)
        self._y_near_spin.setRange(-5000, 5000)
        self._y_near_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._y_near_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Y Near (Foreground):", self._y_near_spin)

        self._scale_near_spin = InspectorDoubleSpinBox(parent=self._scaling_box)
        self._scale_near_spin.setRange(0.01, 10.0)
        self._scale_near_spin.setSingleStep(0.05)
        self._scale_near_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._scale_near_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Scale Near:", self._scale_near_spin)

        self._y_far_spin = InspectorSpinBox(parent=self._scaling_box)
        self._y_far_spin.setRange(-5000, 5000)
        self._y_far_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._y_far_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Y Far (Background):", self._y_far_spin)

        self._scale_far_spin = InspectorDoubleSpinBox(parent=self._scaling_box)
        self._scale_far_spin.setRange(0.01, 10.0)
        self._scale_far_spin.setSingleStep(0.05)
        self._scale_far_spin.valueChanged.connect(lambda _: self._on_perspective_preview())
        self._scale_far_spin.editingFinished.connect(self._on_values_committed)
        scale_form.addRow("Scale Far:", self._scale_far_spin)

        self._layout.addWidget(self._scaling_box)

    def refresh(self) -> None:
        """Update fields from player scene model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        self._refresh_spawn_and_actions()
        self._refresh_perspective_section()

    def _refresh_spawn_and_actions(self) -> None:
        """Synchronize start position, initial action, and initial cutscene controls."""
        player = self._context.scene.player

        self._x_spin.blockSignals(True)
        self._y_spin.blockSignals(True)
        if player.start_point is not None:
            self._x_spin.setValue(player.start_point.x)
            self._y_spin.setValue(player.start_point.y)
        else:
            self._x_spin.setValue(0)
            self._y_spin.setValue(0)
        self._x_spin.blockSignals(False)
        self._y_spin.blockSignals(False)

        self._action_combo.blockSignals(True)
        current_action = player.initial_action or "wait"
        if self._action_combo.findText(current_action) < 0:
            self._action_combo.addItem(current_action)
        self._action_combo.setCurrentText(current_action)
        self._action_combo.blockSignals(False)

        self._initial_cutscene_combo.blockSignals(True)
        self._initial_cutscene_combo.clear()
        self._initial_cutscene_combo.addItem("(None)", None)
        for cutscene_id in sorted(self._context.scene.cutscenes.keys()):
            self._initial_cutscene_combo.addItem(cutscene_id, cutscene_id)
        current_cutscene = self._context.scene.initial_cutscene
        target_idx = self._initial_cutscene_combo.findData(current_cutscene)
        self._initial_cutscene_combo.setCurrentIndex(target_idx if target_idx >= 0 else 0)
        self._initial_cutscene_combo.blockSignals(False)

        player_manifest = self._context.resolve_asset_path(relative_path="shared/sprites/player/player.yaml")
        defaults = (
            load_sprite_manifest_defaults(manifest_path=player_manifest)
            if player_manifest is not None
            else SpriteDefaultsModel()
        )
        self._draw_shadow_row.sync_state(
            override_value=player.draw_shadow,
            inherited_value=defaults.draw_shadow,
            supports_inherit=True,
        )
        self._anchor_offset_y_row.sync_state(
            override_value=player.anchor_offset_y,
            inherited_value=defaults.anchor_offset_y,
            supports_inherit=True,
        )
        self._elevation_row.sync_state(
            override_value=player.elevation,
            inherited_value=defaults.elevation,
            supports_inherit=True,
        )

    def _refresh_perspective_section(self) -> None:
        """Synchronize perspective scaling mode, spinboxes, and informational notice."""
        player = self._context.scene.player
        scene_scaling = self._context.scene.scenery.perspective_scaling

        if player.perspective_scaling is not None:
            mode = _MODE_CUSTOM
            display_scaling: PerspectiveScalingModel | None = player.perspective_scaling
        elif player.is_inheriting_perspective:
            mode = _MODE_INHERIT
            display_scaling = scene_scaling
        else:
            mode = _MODE_DISABLED
            display_scaling = None

        widgets = (
            self._perspective_mode_combo,
            self._y_near_spin,
            self._scale_near_spin,
            self._y_far_spin,
            self._scale_far_spin,
        )
        for widget in widgets:
            widget.blockSignals(True)
        try:
            mode_idx = self._perspective_mode_combo.findData(mode)
            self._perspective_mode_combo.setCurrentIndex(mode_idx if mode_idx >= 0 else 0)
            is_custom = mode == _MODE_CUSTOM
            for spin in (self._y_near_spin, self._scale_near_spin, self._y_far_spin, self._scale_far_spin):
                spin.setEnabled(is_custom)
            if display_scaling is not None:
                self._y_near_spin.setValue(display_scaling.y_near)
                self._scale_near_spin.setValue(display_scaling.scale_near)
                self._y_far_spin.setValue(display_scaling.y_far)
                self._scale_far_spin.setValue(display_scaling.scale_far)
        finally:
            for widget in widgets:
                widget.blockSignals(False)

        self._update_perspective_info_label(mode=mode, scene_scaling=scene_scaling)

    def _update_perspective_info_label(
        self,
        *,
        mode: str,
        scene_scaling: PerspectiveScalingModel | None,
    ) -> None:
        """Update the non-blocking informational banner for the active perspective mode."""
        if mode == _MODE_INHERIT:
            if scene_scaling is not None:
                text = (
                    f"Inheriting scene perspective (Y: {scene_scaling.y_near} -> {scene_scaling.y_far}, "
                    f"Scale: {scene_scaling.scale_near:.2f} -> {scene_scaling.scale_far:.2f})."
                )
            else:
                text = "No scene global perspective configured (using base scale)."
        elif mode == _MODE_CUSTOM and scene_scaling is not None:
            text = "Info: Overrides scene global perspective scaling."
        elif mode == _MODE_DISABLED and scene_scaling is not None:
            text = "Info: Scene global perspective scaling is disabled for this entity."
        else:
            text = ""

        self._perspective_info_label.setText(text)
        self._perspective_info_label.setVisible(bool(text))

    def _on_perspective_preview(self) -> None:
        """Live-preview custom player perspective scaling without pushing an undo command."""
        if str(self._perspective_mode_combo.currentData()) != _MODE_CUSTOM:
            return
        player = self._context.scene.player
        if not self._has_ps_preview_baseline:
            current = player.perspective_scaling
            self._ps_preview_baseline = current.model_copy(deep=True) if current is not None else None
            self._has_ps_preview_baseline = True
        self._is_previewing = True
        try:
            player.perspective_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value(),
                scale_near=self._scale_near_spin.value(),
                y_far=self._y_far_spin.value(),
                scale_far=self._scale_far_spin.value(),
            )
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_perspective_mode_changed(self) -> None:
        """Commit 3-mode perspective scaling transition via atomic UpdatePlayerPropertyCommand."""
        self._has_ps_preview_baseline = False
        self._ps_preview_baseline = None
        mode = str(self._perspective_mode_combo.currentData())
        if mode == _MODE_CUSTOM:
            scene_ps = self._context.scene.scenery.perspective_scaling
            new_scaling = (
                scene_ps.model_copy(deep=True)
                if scene_ps is not None
                else PerspectiveScalingModel(
                    y_near=self._y_near_spin.value() or 100,
                    scale_near=self._scale_near_spin.value() if self._scale_near_spin.value() > 0.01 else 1.0,
                    y_far=self._y_far_spin.value() or 300,
                    scale_far=self._scale_far_spin.value() if self._scale_far_spin.value() > 0.01 else 0.5,
                )
            )
            cmd = UpdatePlayerPropertyCommand(
                context=self._context,
                perspective_scaling=new_scaling,
                is_inheriting_perspective=True,
                text="Set Player Custom Perspective Scaling",
            )
        elif mode == _MODE_INHERIT:
            cmd = UpdatePlayerPropertyCommand(
                context=self._context,
                clear_perspective_scaling=True,
                is_inheriting_perspective=True,
                text="Inherit Scene Perspective Scaling for Player",
            )
        else:
            cmd = UpdatePlayerPropertyCommand(
                context=self._context,
                clear_perspective_scaling=True,
                is_inheriting_perspective=False,
                text="Disable Perspective Scaling for Player",
            )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_start_point_preview(self) -> None:
        """Live-preview player start coordinates on canvas without pushing an undo command."""
        player = self._context.scene.player
        if not self._has_start_preview_origin:
            self._preview_start_origin = (
                player.start_point.model_copy(deep=True) if player.start_point is not None else None
            )
            self._has_start_preview_origin = True
        self._is_previewing = True
        try:
            player.start_point = PixelPoint(x=self._x_spin.value(), y=self._y_spin.value())
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_values_committed(self) -> None:
        """Handle editing finished on coordinate and custom perspective parameter spinboxes."""
        new_start = PixelPoint(x=self._x_spin.value(), y=self._y_spin.value())
        new_action = self._action_combo.currentText()
        mode = str(self._perspective_mode_combo.currentData())

        new_scaling: PerspectiveScalingModel | None = None
        if mode == _MODE_CUSTOM:
            new_scaling = PerspectiveScalingModel(
                y_near=self._y_near_spin.value(),
                scale_near=self._scale_near_spin.value(),
                y_far=self._y_far_spin.value(),
                scale_far=self._scale_far_spin.value(),
            )

        player = self._context.scene.player
        if self._has_start_preview_origin:
            player.start_point = (
                self._preview_start_origin.model_copy(deep=True) if self._preview_start_origin is not None else None
            )
            self._has_start_preview_origin = False
            self._preview_start_origin = None
        if self._has_ps_preview_baseline:
            player.perspective_scaling = (
                self._ps_preview_baseline.model_copy(deep=True) if self._ps_preview_baseline is not None else None
            )
            self._has_ps_preview_baseline = False
            self._ps_preview_baseline = None

        target_inherit = mode != _MODE_DISABLED
        if (
            player.start_point == new_start
            and (player.initial_action or "wait") == new_action
            and player.perspective_scaling == new_scaling
            and player.is_inheriting_perspective == target_inherit
        ):
            return

        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            start_point=new_start,
            initial_action=new_action,
            perspective_scaling=new_scaling,
            clear_perspective_scaling=mode != _MODE_CUSTOM,
            is_inheriting_perspective=target_inherit,
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_initial_cutscene_changed(self) -> None:
        """Commit SceneModel.initial_cutscene changes via QUndoCommand."""
        selected = self._initial_cutscene_combo.currentData()
        new_id = str(selected) if selected is not None else None
        if self._context.scene.initial_cutscene == new_id:
            return
        cmd = UpdateInitialCutsceneCommand(context=self._context, cutscene_id=new_id)
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_draw_shadow_toggled(self, *, checked: bool) -> None:
        """Commit PlayerSceneModel.draw_shadow override via atomic UpdatePlayerPropertyCommand."""
        if self._context.scene.player.draw_shadow == checked:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            draw_shadow=checked,
            text="Toggle Player Drop Shadow",
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_draw_shadow_reset(self) -> None:
        """Reset PlayerSceneModel.draw_shadow back to None (inherited) via atomic command."""
        if self._context.scene.player.draw_shadow is None:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            clear_draw_shadow=True,
            text="Reset Player Drop Shadow to Inherited",
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_anchor_offset_y_preview(self, *, value: int) -> None:
        """Apply live in-place player anchor_offset_y preview without pushing to undo stack."""
        player = self._context.scene.player
        self._is_previewing = True
        try:
            player.anchor_offset_y = value
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_anchor_offset_y_committed(self, *, value: int, old_value: int | None) -> None:
        """Commit PlayerSceneModel.anchor_offset_y via atomic UpdatePlayerPropertyCommand."""
        if old_value == value:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            anchor_offset_y=value,
            old_anchor_offset_y=old_value,
            has_old_anchor_offset_y=True,
            text="Update Player Anchor Offset Y",
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_anchor_offset_y_reset(self) -> None:
        """Reset PlayerSceneModel.anchor_offset_y back to None (inherited) via atomic command."""
        if self._context.scene.player.anchor_offset_y is None:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            clear_anchor_offset_y=True,
            text="Reset Player Anchor Offset Y to Inherited",
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_elevation_preview(self, *, value: int) -> None:
        """Apply live in-place player elevation preview without pushing to undo stack."""
        player = self._context.scene.player
        self._is_previewing = True
        try:
            player.elevation = value
            self._context.environment_changed.emit()
        finally:
            self._is_previewing = False

    def _on_elevation_committed(self, *, value: int, old_value: int | None) -> None:
        """Commit PlayerSceneModel.elevation via atomic UpdatePlayerPropertyCommand."""
        if old_value == value:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            elevation=value,
            old_elevation=old_value,
            has_old_elevation=True,
            text="Update Player Elevation",
        )
        self._context.push_command(command=cmd)
        self.refresh()

    def _on_elevation_reset(self) -> None:
        """Reset PlayerSceneModel.elevation back to None (inherited) via atomic command."""
        if self._context.scene.player.elevation is None:
            return
        cmd = UpdatePlayerPropertyCommand(
            context=self._context,
            clear_elevation=True,
            text="Reset Player Elevation to Inherited",
        )
        self._context.push_command(command=cmd)
        self.refresh()
