"""Visual component card for drawing inspector."""

import contextlib
from pathlib import Path

import shiboken6
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.dialogs.spritesheet_picker import SpriteSheetPicker
from pacdesigner.state.document_context import DocumentContext
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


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

        # Drawbox sub-group
        self._drawbox_group = QGroupBox("Drawbox Coordinates", self)
        db_form = QFormLayout(self._drawbox_group)

        self._x1_spin = QSpinBox(self._drawbox_group)
        self._x1_spin.setRange(-9999, 9999)
        self._x1_spin.valueChanged.connect(lambda _: self._on_drawbox_x_changed())
        self._y1_spin = QSpinBox(self._drawbox_group)
        self._y1_spin.setRange(-9999, 9999)
        self._y1_spin.valueChanged.connect(lambda _: self._on_drawbox_y_changed())
        db_form.addRow("Bottom-Left (X1, Y1):", self._make_pair_row(w1=self._x1_spin, w2=self._y1_spin))

        self._x2_spin = QSpinBox(self._drawbox_group)
        self._x2_spin.setRange(-9999, 9999)
        self._x2_spin.valueChanged.connect(lambda _: self._on_drawbox_x_changed())
        self._y2_spin = QSpinBox(self._drawbox_group)
        self._y2_spin.setRange(-9999, 9999)
        self._y2_spin.valueChanged.connect(lambda _: self._on_drawbox_y_changed())
        db_form.addRow("Top-Right (X2, Y2):", self._make_pair_row(w1=self._x2_spin, w2=self._y2_spin))

        self._aspect_lock_chk = QCheckBox("Lock aspect ratio", self._drawbox_group)
        db_form.addRow("", self._aspect_lock_chk)
        form.addRow(self._drawbox_group)

    def _init_entity_properties(self, *, form: QFormLayout) -> None:
        """Initialize ground offset, scale, speed, and shadow controls."""
        # Ground offset
        self._ground_offset_spin = QSpinBox(self)
        self._ground_offset_spin.setRange(-9999, 9999)
        self._ground_offset_spin.setSingleStep(1)
        self._ground_offset_spin.setToolTip("Vertical visual offset for ground alignment and depth sorting")
        self._ground_offset_spin.valueChanged.connect(lambda val: self._on_ground_offset_changed(value=val))
        form.addRow("Ground Offset:", self._ground_offset_spin)

        # Scale factor
        self._scale_spin = QDoubleSpinBox(self)
        self._scale_spin.setRange(0.01, 50.0)
        self._scale_spin.setSingleStep(0.1)
        self._scale_spin.setValue(1.0)
        self._scale_spin.valueChanged.connect(lambda val: self._on_scale_changed(value=val))
        form.addRow("Scale Factor:", self._scale_spin)

        # Speed
        self._speed_spin = QDoubleSpinBox(self)
        self._speed_spin.setRange(0.0, 5000.0)
        self._speed_spin.setSingleStep(5.0)
        self._speed_spin.setValue(0.0)
        self._speed_spin.valueChanged.connect(lambda val: self._on_speed_changed(value=val))
        form.addRow("Speed (px/s):", self._speed_spin)

        # Draw shadow
        self._draw_shadow_chk = QCheckBox("Render drop shadow", self)
        self._draw_shadow_chk.toggled.connect(lambda val: self._on_draw_shadow_toggled(checked=val))
        form.addRow("Shadow:", self._draw_shadow_chk)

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
        ground_offset: int,
        scale: float | None = None,
        speed: float | None = None,
        draw_shadow: bool | None = None,
    ) -> None:
        """Update fields from drawing model."""
        if not shiboken6.isValid(self):
            return
        self._image_edit.setText(image_text)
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

        self._ground_offset_spin.blockSignals(True)
        self._ground_offset_spin.setValue(ground_offset)
        self._ground_offset_spin.blockSignals(False)

        # Dynamic entity properties
        self._scale_spin.setVisible(not is_static)
        self._speed_spin.setVisible(not is_static)
        self._draw_shadow_chk.setVisible(not is_static)

        if not is_static:
            self._scale_spin.blockSignals(True)
            self._scale_spin.setValue(float(scale) if scale is not None else 1.0)
            self._scale_spin.blockSignals(False)

            self._speed_spin.blockSignals(True)
            self._speed_spin.setValue(float(speed) if speed is not None else 0.0)
            self._speed_spin.blockSignals(False)

            self._draw_shadow_chk.blockSignals(True)
            self._draw_shadow_chk.setChecked(bool(draw_shadow) if draw_shadow is not None else True)
            self._draw_shadow_chk.blockSignals(False)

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
            parent=self,
        )
        if dlg.exec() == ScopedAssetPicker.DialogCode.Accepted:
            selected = dlg.get_selected_asset()
            if selected:
                self._context.update_drawing_properties(
                    drawing_id=self._drawing_id,
                    image=selected,
                )
                updated_drawing = self._context.get_drawing(drawing_id=self._drawing_id)
                if updated_drawing and isinstance(updated_drawing, StaticImageDrawingModel):
                    self.refresh(
                        image_text=selected,
                        is_static=True,
                        drawbox=[
                            updated_drawing.drawbox.bottom_left.x,
                            updated_drawing.drawbox.bottom_left.y,
                            updated_drawing.drawbox.top_right.x,
                            updated_drawing.drawbox.top_right.y,
                        ]
                        if updated_drawing.drawbox
                        else None,
                        ground_offset=updated_drawing.ground_offset,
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
        """Read native aspect ratio (width / height) from image file."""
        asset_path = self._image_edit.text()
        if not asset_path or asset_path == "(None)":
            return 1.0

        root = self._context.project_root or Path.cwd()
        abs_p = root / asset_path
        reader = QImageReader(str(abs_p))
        sz = reader.size()
        if sz.isValid() and sz.height() > 0:
            return sz.width() / sz.height()
        return 1.0

    def _commit_drawbox(self) -> None:
        """Commit drawbox coordinates to drawing model."""
        new_box = [self._x1_spin.value(), self._y1_spin.value(), self._x2_spin.value(), self._y2_spin.value()]
        self._context.update_drawing_properties(drawing_id=self._drawing_id, drawbox=new_box)

    def _on_ground_offset_changed(self, *, value: int) -> None:
        """Update ground offset."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, ground_offset=value)

    def _on_scale_changed(self, *, value: float) -> None:
        """Update visual scale factor."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, scale=float(value))

    def _on_speed_changed(self, *, value: float) -> None:
        """Update movement speed."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, speed=float(value))

    def _on_draw_shadow_toggled(self, *, checked: bool) -> None:
        """Update drop shadow rendering."""
        self._context.update_drawing_properties(drawing_id=self._drawing_id, draw_shadow=bool(checked))
