"""Visual component card for drawing inspector."""

import contextlib
from pathlib import Path

import shiboken6
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QWidget,
)

from pacdesigner.commands.drawing_commands import (
    UpdateDrawingAssetCommand,
    UpdateDrawingFlipCommand,
    UpdateDrawingShadowCommand,
    UpdateDrawingVerticalOffsetsCommand,
)
from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.dialogs.spritesheet_picker import SpriteSheetPicker
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.inspector.sprite_visual_override_widgets import (
    OverrideCheckBoxRow,
    OverrideSpinBoxRow,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.exceptions import EngineError
from pacframework.rendering.animation.models import (
    SpriteDefaultsModel,
    load_sprite_manifest_defaults,
)
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.object_sheet import resolve_object_sheet_region


class DrawingVisualSection(QGroupBox):
    """Visual properties and drawbox sub-section of DrawingInspector."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize visual section widget.

        Args:
            drawing_id: Target drawing identifier.
            context: Document context.
            parent: Optional parent widget.
        """
        super().__init__("Visual Asset & Geometry", parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context
        self._current_object_id: str | None = None
        self._is_previewing: bool = False

        form = QFormLayout(self)
        self._init_asset_and_drawbox(form=form)
        self._init_entity_properties(form=form)

    def _init_asset_and_drawbox(self, *, form: QFormLayout) -> None:
        """Initialize asset picker and drawbox coordinate controls."""
        # Asset path
        self._image_edit = QLineEdit(self)
        self._image_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse...", self)
        browse_btn.clicked.connect(self._on_browse_asset)
        self._create_sprite_btn = QPushButton("Create Sprite", self)
        self._create_sprite_btn.clicked.connect(self._on_create_sprite)
        img_row = QHBoxLayout()
        img_row.addWidget(self._image_edit)
        img_row.addWidget(browse_btn)
        img_row.addWidget(self._create_sprite_btn)
        form.addRow("Asset File:", img_row)

        # Object ID (for Object-Sheet Manifests)
        self._object_id_edit = QLineEdit(self)
        self._object_id_edit.setReadOnly(True)
        self._object_id_edit.setPlaceholderText("(Standalone image)")
        self._object_id_label = QLabel("Object ID:", self)
        form.addRow(self._object_id_label, self._object_id_edit)

        # Drawbox sub-group
        self._drawbox_group = QGroupBox("Drawbox Coordinates", self)
        db_form = QFormLayout(self._drawbox_group)

        self._x1_spin = InspectorSpinBox(parent=self._drawbox_group)
        self._x1_spin.setRange(-9999, 9999)
        self._x1_spin.editingFinished.connect(self._on_drawbox_x_changed)
        self._y1_spin = InspectorSpinBox(parent=self._drawbox_group)
        self._y1_spin.setRange(-9999, 9999)
        self._y1_spin.editingFinished.connect(self._on_drawbox_y_changed)
        db_form.addRow("Bottom-Left (X1, Y1):", self._make_pair_row(w1=self._x1_spin, w2=self._y1_spin))

        self._x2_spin = InspectorSpinBox(parent=self._drawbox_group)
        self._x2_spin.setRange(-9999, 9999)
        self._x2_spin.editingFinished.connect(self._on_drawbox_x_changed)
        self._y2_spin = InspectorSpinBox(parent=self._drawbox_group)
        self._y2_spin.setRange(-9999, 9999)
        self._y2_spin.editingFinished.connect(self._on_drawbox_y_changed)
        db_form.addRow("Top-Right (X2, Y2):", self._make_pair_row(w1=self._x2_spin, w2=self._y2_spin))

        self._aspect_lock_chk = QCheckBox("Lock aspect ratio", self._drawbox_group)
        db_form.addRow("", self._aspect_lock_chk)
        form.addRow(self._drawbox_group)

    def _init_entity_properties(self, *, form: QFormLayout) -> None:
        """Initialize anchor offset Y, elevation, scale, speed, and shadow controls."""
        # Anchor Offset Y (two-tier spinner dispatch per P-CDE-QT6-013)
        self._anchor_offset_y_row = OverrideSpinBoxRow(
            minimum=-9999,
            maximum=9999,
            step=1,
            tooltip="Vertical pixels from bottom of sprite/drawbox to the object's ground-contact base line",
            parent=self,
        )
        self._anchor_offset_y_spin = self._anchor_offset_y_row.spinbox
        self._anchor_offset_y_row.preview_changed.connect(lambda val: self._on_anchor_offset_y_preview(value=val))
        self._anchor_offset_y_row.override_committed.connect(
            lambda val, old_val: self._on_anchor_offset_y_committed(value=val, old_value=old_val)
        )
        self._anchor_offset_y_row.reset_requested.connect(self._on_anchor_offset_y_reset)
        form.addRow("Anchor Offset Y:", self._anchor_offset_y_row)

        # Elevation (two-tier spinner dispatch per P-CDE-QT6-013)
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
        form.addRow("Elevation:", self._elevation_row)

        # Scale factor
        self._scale_spin = InspectorDoubleSpinBox(parent=self)
        self._scale_spin.setRange(0.01, 50.0)
        self._scale_spin.setSingleStep(0.1)
        self._scale_spin.setValue(1.0)
        self._scale_spin.editingFinished.connect(lambda: self._on_scale_changed(value=self._scale_spin.value()))
        form.addRow("Scale Factor:", self._scale_spin)

        # Speed
        self._speed_spin = InspectorDoubleSpinBox(parent=self)
        self._speed_spin.setRange(0.0, 5000.0)
        self._speed_spin.setSingleStep(5.0)
        self._speed_spin.setValue(0.0)
        self._speed_spin.editingFinished.connect(lambda: self._on_speed_changed(value=self._speed_spin.value()))
        form.addRow("Speed (px/s):", self._speed_spin)

        # Draw shadow
        self._draw_shadow_row = OverrideCheckBoxRow(label="Render drop shadow", parent=self)
        self._draw_shadow_chk = self._draw_shadow_row.checkbox
        self._draw_shadow_row.override_toggled.connect(lambda val: self._on_draw_shadow_toggled(checked=val))
        self._draw_shadow_row.reset_requested.connect(self._on_draw_shadow_reset)
        form.addRow("Shadow:", self._draw_shadow_row)

        # Load-time orientation mirroring (static & moving images only)
        self._build_flip_controls(form=form)

    def _build_flip_controls(self, *, form: QFormLayout) -> None:
        """Initialize horizontal and vertical load-time mirror checkboxes."""
        self._flip_label = QLabel("Mirror:", self)
        self._flip_row_widget = QWidget(self)
        flip_layout = QHBoxLayout(self._flip_row_widget)
        flip_layout.setContentsMargins(0, 0, 0, 0)
        self._flip_x_chk = QCheckBox("Flip Horizontal", self._flip_row_widget)
        self._flip_y_chk = QCheckBox("Flip Vertical", self._flip_row_widget)
        self._flip_x_chk.toggled.connect(
            lambda val: self._on_flip_toggled(is_flipped_x=bool(val), is_flipped_y=self._flip_y_chk.isChecked())
        )
        self._flip_y_chk.toggled.connect(
            lambda val: self._on_flip_toggled(is_flipped_x=self._flip_x_chk.isChecked(), is_flipped_y=bool(val))
        )
        flip_layout.addWidget(self._flip_x_chk)
        flip_layout.addWidget(self._flip_y_chk)
        flip_layout.addStretch()
        form.addRow(self._flip_label, self._flip_row_widget)

    def _sync_flip_controls(self, *, is_flippable: bool, is_flipped_x: bool, is_flipped_y: bool) -> None:
        """Synchronize flip checkbox visibility and checked state without re-emitting signals."""
        self._flip_label.setVisible(is_flippable)
        self._flip_row_widget.setVisible(is_flippable)
        if is_flippable:
            self._flip_x_chk.blockSignals(True)
            self._flip_x_chk.setChecked(is_flipped_x)
            self._flip_x_chk.blockSignals(False)

            self._flip_y_chk.blockSignals(True)
            self._flip_y_chk.setChecked(is_flipped_y)
            self._flip_y_chk.blockSignals(False)

    @staticmethod
    def _make_pair_row(*, w1: QWidget, w2: QWidget) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addWidget(w1)
        row.addWidget(w2)
        return row

    def refresh(
        self,
        *,
        image_text: str,
        is_static: bool,
        drawbox: list[int] | None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
        object_id: str | None = None,
        scale: float | None = None,
        speed: float | None = None,
        draw_shadow: bool | None = None,
        is_flippable: bool = False,
        is_flipped_x: bool = False,
        is_flipped_y: bool = False,
    ) -> None:
        """Update fields from drawing model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return
        self._current_object_id = object_id
        self._image_edit.setText(image_text)
        self._object_id_edit.setText(object_id or "")
        show_object_id = object_id is not None
        self._object_id_label.setVisible(show_object_id)
        self._object_id_edit.setVisible(show_object_id)
        self._create_sprite_btn.setVisible(not is_static)
        self._drawbox_group.setVisible(is_static)
        if is_static and drawbox is not None and len(drawbox) == 4:
            self._x1_spin.blockSignals(True)
            self._x1_spin.setValue(drawbox[0])
            self._x1_spin.blockSignals(False)

            self._x2_spin.blockSignals(True)
            self._x2_spin.setValue(drawbox[2])
            self._x2_spin.blockSignals(False)

            self._y1_spin.blockSignals(True)
            self._y1_spin.setValue(drawbox[1])
            self._y1_spin.blockSignals(False)

            self._y2_spin.blockSignals(True)
            self._y2_spin.setValue(drawbox[3])
            self._y2_spin.blockSignals(False)

        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        supports_inherit = isinstance(drawing, AnimatedSpriteDrawingModel)
        defaults = SpriteDefaultsModel()
        if supports_inherit and image_text and image_text != "(None)":
            resolved_manifest = self._context.resolve_asset_path(relative_path=image_text)
            if resolved_manifest is not None:
                defaults = load_sprite_manifest_defaults(manifest_path=resolved_manifest)

        self._anchor_offset_y_row.sync_state(
            override_value=anchor_offset_y,
            inherited_value=defaults.anchor_offset_y,
            supports_inherit=supports_inherit,
        )
        self._elevation_row.sync_state(
            override_value=elevation,
            inherited_value=defaults.elevation,
            supports_inherit=supports_inherit,
        )

        # Dynamic entity properties
        self._scale_spin.setVisible(not is_static)
        self._speed_spin.setVisible(not is_static)
        self._draw_shadow_row.setVisible(not is_static)

        if not is_static:
            self._scale_spin.blockSignals(True)
            self._scale_spin.setValue(float(scale) if scale is not None else 1.0)
            self._scale_spin.blockSignals(False)

            self._speed_spin.blockSignals(True)
            self._speed_spin.setValue(float(speed) if speed is not None else 0.0)
            self._speed_spin.blockSignals(False)

            self._draw_shadow_row.sync_state(
                override_value=draw_shadow,
                inherited_value=defaults.draw_shadow,
                supports_inherit=supports_inherit,
            )

        self._sync_flip_controls(
            is_flippable=is_flippable,
            is_flipped_x=is_flipped_x,
            is_flipped_y=is_flipped_y,
        )

    def _on_create_sprite(self) -> None:
        """Open LPC Sprite Creator dialog and auto-assign exported manifest."""
        from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog
        from pacdesigner.state.workspace_manager import WorkspaceManager

        default_dir = (
            self._context.project_root / "assets" / "sprites" if self._context.project_root is not None else None
        )
        assets_dir = Path("localtools/lpc-spritesheets/")
        if self._context.project_root is not None:
            ws_mgr = WorkspaceManager(project_root=self._context.project_root)
            ws_mgr.load_config()
            assets_dir = Path(ws_mgr.config.lpc_spritesheets_dir)

        dialog = LpcSpriteCreatorDialog(
            assets_dir=assets_dir,
            default_dir=default_dir,
            parent=self,
        )
        dialog.sprite_exported.connect(lambda p: self._on_sprite_exported(manifest_path=p))
        dialog.exec()

    def _on_sprite_exported(self, *, manifest_path: Path) -> None:
        """Assign the exported sprite manifest path to the active drawable."""
        rel_path = str(manifest_path)
        if self._context.project_root is not None:
            with contextlib.suppress(ValueError):
                rel_path = manifest_path.relative_to(self._context.project_root).as_posix()
        self._context.update_drawing_properties(
            drawing_id=self._drawing_id,
            image=rel_path,
        )
        self._image_edit.setText(rel_path)

    def _on_browse_asset(self) -> None:
        """Open scoped asset picker for drawing image."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        current_val = self._image_edit.text() if self._image_edit.text() != "(None)" else None

        if isinstance(drawing, AnimatedSpriteDrawingModel):
            sprite_dlg = SpriteSheetPicker(
                context=self._context,
                current_asset=current_val,
                parent=self,
            )
            if sprite_dlg.exec() == SpriteSheetPicker.DialogCode.Accepted:
                selected_yaml = sprite_dlg.get_selected_asset()
                if selected_yaml:
                    self._context.update_drawing_properties(
                        drawing_id=self._drawing_id,
                        image=selected_yaml,
                    )
                    self._image_edit.setText(selected_yaml)
            return

        dlg = ScopedAssetPicker(
            context=self._context,
            scope_dir="assets/objects",
            current_asset=current_val,
            current_object_id=self._current_object_id,
            scene_bundle_dir=self._context.scene_bundle_dir,
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selection = dlg.get_selected_asset_selection()
            if selection is not None:
                cmd = UpdateDrawingAssetCommand(
                    context=self._context,
                    drawing_id=self._drawing_id,
                    new_image=selection.asset_path,
                    new_object_id=selection.object_id,
                )
                self._context.push_command(command=cmd)
                updated_drawing = self._context.get_drawing(drawing_id=self._drawing_id)
                if updated_drawing and isinstance(updated_drawing, StaticImageDrawingModel):
                    self.refresh(
                        image_text=updated_drawing.image,
                        is_static=True,
                        object_id=updated_drawing.object_id,
                        drawbox=[
                            updated_drawing.drawbox.bottom_left.x,
                            updated_drawing.drawbox.bottom_left.y,
                            updated_drawing.drawbox.top_right.x,
                            updated_drawing.drawbox.top_right.y,
                        ]
                        if updated_drawing.drawbox
                        else None,
                        anchor_offset_y=updated_drawing.anchor_offset_y,
                        elevation=updated_drawing.elevation,
                        is_flippable=True,
                        is_flipped_x=updated_drawing.is_flipped_x,
                        is_flipped_y=updated_drawing.is_flipped_y,
                    )
                elif updated_drawing and isinstance(updated_drawing, MovingImageDrawingModel):
                    self.refresh(
                        image_text=updated_drawing.image,
                        is_static=False,
                        object_id=updated_drawing.object_id,
                        drawbox=None,
                        anchor_offset_y=updated_drawing.anchor_offset_y,
                        elevation=updated_drawing.elevation,
                        scale=updated_drawing.scale,
                        speed=updated_drawing.speed,
                        draw_shadow=updated_drawing.draw_shadow,
                        is_flippable=True,
                        is_flipped_x=updated_drawing.is_flipped_x,
                        is_flipped_y=updated_drawing.is_flipped_y,
                    )

    def _on_drawbox_x_changed(self) -> None:
        """Recalculate Y bounds if aspect is locked."""
        x1, x2 = self._x1_spin.value(), self._x2_spin.value()
        w = abs(x2 - x1)
        if self._aspect_lock_chk.isChecked():
            aspect = self._get_native_aspect()
            h = round(w / aspect) if aspect > 0.0 else w
            y1 = self._y1_spin.value()
            self._y2_spin.setValue(y1 + h)

        self._commit_drawbox()

    def _on_drawbox_y_changed(self) -> None:
        """Recalculate X bounds if aspect is locked."""
        y1, y2 = self._y1_spin.value(), self._y2_spin.value()
        h = abs(y2 - y1)
        if self._aspect_lock_chk.isChecked():
            aspect = self._get_native_aspect()
            w = round(h * aspect) if aspect > 0.0 else h
            x1 = self._x1_spin.value()
            self._x2_spin.setValue(x1 + w)

        self._commit_drawbox()

    def _get_native_aspect(self) -> float:
        """Read native aspect ratio (width / height) from standalone image or Object-Sheet region."""
        asset_path = self._image_edit.text()
        if not asset_path or asset_path == "(None)":
            return 1.0

        root = self._context.project_root or Path.cwd()
        abs_p = self._context.resolve_asset_path(relative_path=asset_path) or (root / asset_path)
        if self._current_object_id is not None:
            manifest_candidate = abs_p if abs_p.is_file() else Path(asset_path)
            try:
                _, region = resolve_object_sheet_region(
                    manifest_path=manifest_candidate,
                    object_id=self._current_object_id,
                    assets_path=root / "assets",
                )
                return region.width / region.height
            except EngineError:
                return 1.0

        reader = QImageReader(str(abs_p))
        sz = reader.size()
        if sz.isValid() and sz.height() > 0:
            return sz.width() / sz.height()
        return 1.0

    def _commit_drawbox(self) -> None:
        """Commit drawbox coordinates to drawing model."""
        new_box = [self._x1_spin.value(), self._y1_spin.value(), self._x2_spin.value(), self._y2_spin.value()]
        self._context.update_drawing_properties(drawing_id=self._drawing_id, drawbox=new_box)

    def _on_anchor_offset_y_preview(self, *, value: int) -> None:
        """Apply live in-place anchor_offset_y preview without pushing to undo stack."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        self._is_previewing = True
        try:
            drawing.anchor_offset_y = value
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_anchor_offset_y_committed(self, *, value: int, old_value: int | None) -> None:
        """Commit anchor_offset_y edit via atomic UpdateDrawingVerticalOffsetsCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or old_value == value:
            return
        cmd = UpdateDrawingVerticalOffsetsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            anchor_offset_y=value,
            old_anchor_offset_y=old_value,
            has_old_anchor_offset_y=True,
            text="Update Drawing Anchor Offset Y",
        )
        self._context.push_command(command=cmd)

    def _on_anchor_offset_y_reset(self) -> None:
        """Reset drawing anchor_offset_y back to None (inherited) via atomic command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or drawing.anchor_offset_y is None:
            return
        cmd = UpdateDrawingVerticalOffsetsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            clear_anchor_offset_y=True,
            text="Reset Drawing Anchor Offset Y to Inherited",
        )
        self._context.push_command(command=cmd)

    def _on_elevation_preview(self, *, value: int) -> None:
        """Apply live in-place elevation preview without pushing to undo stack."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        self._is_previewing = True
        try:
            drawing.elevation = value
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_elevation_committed(self, *, value: int, old_value: int | None) -> None:
        """Commit elevation edit via atomic UpdateDrawingVerticalOffsetsCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or old_value == value:
            return
        cmd = UpdateDrawingVerticalOffsetsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            elevation=value,
            old_elevation=old_value,
            has_old_elevation=True,
            text="Update Drawing Elevation",
        )
        self._context.push_command(command=cmd)

    def _on_elevation_reset(self) -> None:
        """Reset drawing elevation back to None (inherited) via atomic command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or drawing.elevation is None:
            return
        cmd = UpdateDrawingVerticalOffsetsCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            clear_elevation=True,
            text="Reset Drawing Elevation to Inherited",
        )
        self._context.push_command(command=cmd)

    def _on_scale_changed(self, *, value: float) -> None:
        """Update visual scale factor."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, scale=float(value))

    def _on_speed_changed(self, *, value: float) -> None:
        """Update movement speed."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, speed=float(value))

    def _on_draw_shadow_toggled(self, *, checked: bool) -> None:
        """Dispatch an atomic undo command to update drop-shadow rendering."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)) and drawing.draw_shadow == bool(
            checked
        ):
            return
        cmd = UpdateDrawingShadowCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            draw_shadow=bool(checked),
        )
        self._context.push_command(command=cmd)

    def _on_draw_shadow_reset(self) -> None:
        """Reset drawing draw_shadow back to None (inherited) via atomic command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, AnimatedSpriteDrawingModel) or drawing.draw_shadow is None:
            return
        cmd = UpdateDrawingShadowCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            draw_shadow=None,
            text="Reset Drawing Drop Shadow to Inherited",
        )
        self._context.push_command(command=cmd)

    def _on_flip_toggled(self, *, is_flipped_x: bool, is_flipped_y: bool) -> None:
        """Dispatch an atomic undo command to update load-time flip_x and flip_y flags."""
        cmd = UpdateDrawingFlipCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_flip_x=is_flipped_x,
            new_flip_y=is_flipped_y,
        )
        self._context.undo_stack.push(cmd)
